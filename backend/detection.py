"""Real-time recognition using FaceNet embeddings and nearest-neighbor search."""

import base64
from datetime import datetime, timezone
from threading import Lock
import time

import cv2
from sqlalchemy.orm import Session

from .config import settings
from .face_engine import (
    FaceEngineUnavailable,
    FaceValidationError,
    check_liveness,
    create_embedding,
    detect_face_crops,
    match_embedding,
)
from .models import DetectionEvent


_cooldown_lock = Lock()
_last_intruder_alert = 0.0
_liveness_lock = Lock()
_liveness_sequences: dict[str, dict[str, float | int]] = {}


def _cooldown_allows_alert() -> bool:
    global _last_intruder_alert
    now = time.monotonic()
    with _cooldown_lock:
        if now - _last_intruder_alert < settings.alert_cooldown_seconds:
            return False
        _last_intruder_alert = now
        return True


def _liveness_sequence_status(
    camera_location: str,
    is_live: bool,
    now: float | None = None,
) -> tuple[str, int]:
    """Confirm spoof signals across frames and suppress duplicate events."""
    current_time = time.monotonic() if now is None else now
    required = max(1, settings.liveness_confirmation_frames)
    with _liveness_lock:
        if is_live:
            _liveness_sequences.pop(camera_location, None)
            return "live", 0
        state = _liveness_sequences.setdefault(
            camera_location,
            {"failures": 0, "last_event": float("-inf")},
        )
        state["failures"] = int(state["failures"]) + 1
        failures = int(state["failures"])
        if failures < required:
            return "pending", failures
        if current_time - float(state["last_event"]) < settings.spoof_event_cooldown_seconds:
            return "suppressed", failures
        state["last_event"] = current_time
        return "confirmed", failures


def _classify_liveness_signal(
    camera_location: str,
    is_live: bool,
    score: float,
    now: float | None = None,
) -> tuple[str, int]:
    """Separate low-confidence uncertainty from confirmed spoof evidence."""
    if is_live:
        return _liveness_sequence_status(camera_location, True, now)
    if score < settings.liveness_spoof_min_confidence:
        _liveness_sequence_status(camera_location, True, now)
        return "inconclusive", 0
    return _liveness_sequence_status(camera_location, False, now)


def _base64_jpeg(face) -> str:
    success, encoded = cv2.imencode(".jpg", face, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return base64.b64encode(encoded.tobytes()).decode("ascii") if success else ""


def detect_intruder(frame, db: Session, camera_location: str = "Main Entrance"):
    faces = detect_face_crops(frame)
    if not faces:
        return {"status": "no_face", "faces_detected": 0}

    try:
        liveness = check_liveness(frame)
    except (FaceEngineUnavailable, FaceValidationError) as exc:
        return {"status": "error", "message": str(exc)}
    if not liveness.is_live:
        sequence_status, consecutive_failures = _classify_liveness_signal(
            camera_location, False, liveness.score
        )
        if sequence_status == "inconclusive":
            return {
                "status": "liveness_inconclusive",
                "message": (
                    f"Liveness was inconclusive ({liveness.score:.0%} confidence). "
                    "Move closer, face the camera directly, and avoid backlighting."
                ),
                "liveness_score": liveness.score,
                "spoof_confidence_required": settings.liveness_spoof_min_confidence,
                "faces_detected": len(faces),
                "camera_location": camera_location,
            }
        if sequence_status != "confirmed":
            required = max(1, settings.liveness_confirmation_frames)
            message = (
                f"Liveness uncertain ({consecutive_failures}/{required}). "
                "Face the camera directly and improve lighting."
                if sequence_status == "pending"
                else "A spoof event was already recorded; duplicate event suppressed."
            )
            return {
                "status": "liveness_uncertain",
                "message": message,
                "liveness_score": liveness.score,
                "consecutive_failures": consecutive_failures,
                "required_failures": required,
                "faces_detected": len(faces),
                "camera_location": camera_location,
                "event_suppressed": sequence_status == "suppressed",
            }
        detected_at = datetime.now(timezone.utc)
        should_alert = _cooldown_allows_alert()
        evidence_path = None
        if should_alert:
            timestamp = detected_at.strftime("%Y%m%d_%H%M%S_%f")
            evidence_path = settings.evidence_dir / f"spoof_{timestamp}.jpg"
            cv2.imwrite(str(evidence_path), frame)
        event = DetectionEvent(
            event_type="spoof_attempt",
            evidence_path=str(evidence_path) if evidence_path else None,
            detected_at=detected_at,
            camera_location=camera_location,
            notification_status=(
                "queued" if should_alert and settings.email_alerts_enabled
                else "disabled" if should_alert else "not_required"
            ),
            event_metadata={
                "liveness_score": liveness.score,
                "liveness_model": liveness.model,
                "alert_suppressed": not should_alert,
                "faces_detected": len(faces),
                "consecutive_failures": consecutive_failures,
            },
        )
        db.add(event)
        db.flush()
        return {
            "status": "spoof",
            "event_id": event.id,
            "timestamp": detected_at.isoformat(),
            "liveness_score": liveness.score,
            "image_base64": _base64_jpeg(frame),
            "alert_suppressed": not should_alert,
            "faces_detected": len(faces),
            "consecutive_failures": consecutive_failures,
            "camera_location": camera_location,
            "notification_status": event.notification_status,
            "_notification_path": str(evidence_path) if event.notification_status == "queued" else None,
        }

    _classify_liveness_signal(camera_location, True, liveness.score)
    recognized = []
    for face in faces:
        try:
            match = match_embedding(db, create_embedding(face))
        except FaceEngineUnavailable as exc:
            return {"status": "error", "message": str(exc)}

        if match.employee is None:
            detected_at = datetime.now(timezone.utc)
            should_alert = _cooldown_allows_alert()
            evidence_path = None
            if should_alert:
                timestamp = detected_at.strftime("%Y%m%d_%H%M%S_%f")
                evidence_path = settings.evidence_dir / f"intruder_{timestamp}.jpg"
                cv2.imwrite(str(evidence_path), face)
            event = DetectionEvent(
                event_type="intruder",
                confidence=round(match.similarity, 4) if match.similarity is not None else None,
                evidence_path=str(evidence_path) if evidence_path else None,
                detected_at=detected_at,
                camera_location=camera_location,
                notification_status=(
                    "queued" if should_alert and settings.email_alerts_enabled
                    else "disabled" if should_alert else "not_required"
                ),
                event_metadata={
                    "threshold": settings.face_match_threshold,
                    "alert_suppressed": not should_alert,
                    "faces_detected": len(faces),
                    "nearest_sample_id": match.sample_id,
                    "liveness_score": liveness.score,
                    "liveness_model": liveness.model,
                },
            )
            db.add(event)
            db.flush()
            return {
                "status": "intruder",
                "event_id": event.id,
                "timestamp": detected_at.isoformat(),
                "similarity": round(match.similarity, 4) if match.similarity is not None else None,
                "threshold": settings.face_match_threshold,
                "image_base64": _base64_jpeg(face),
                "image_filename": evidence_path.name if evidence_path else None,
                "alert_suppressed": not should_alert,
                "faces_detected": len(faces),
                "liveness_score": liveness.score,
                "camera_location": camera_location,
                "notification_status": event.notification_status,
                "_notification_path": str(evidence_path) if event.notification_status == "queued" else None,
            }
        recognized.append((match.employee, match.similarity))

    employee, similarity = max(recognized, key=lambda item: item[1])
    event = DetectionEvent(
        event_type="recognized",
        employee_id=employee.id,
        confidence=round(similarity, 4),
        detected_at=datetime.now(timezone.utc),
        camera_location=camera_location,
        review_status="resolved",
        event_metadata={
            "threshold": settings.face_match_threshold,
            "faces_detected": len(faces),
            "liveness_score": liveness.score,
            "liveness_model": liveness.model,
        },
    )
    db.add(event)
    db.flush()
    return {
        "status": "employee",
        "event_id": event.id,
        "employee_id": employee.id,
        "employee_code": employee.employee_code,
        "name": employee.full_name,
        "similarity": round(similarity, 4),
        "threshold": settings.face_match_threshold,
        "faces_detected": len(faces),
        "liveness_score": liveness.score,
        "camera_location": camera_location,
        "notification_status": "not_required",
    }
