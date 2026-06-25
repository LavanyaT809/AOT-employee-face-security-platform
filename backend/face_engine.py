"""TensorFlow FaceNet embeddings and scikit-learn nearest-neighbor matching."""

from dataclasses import dataclass

import cv2
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import settings
from .models import Employee, FaceSample


MODEL_NAME = "Facenet512"
EMBEDDING_SIZE = 512


class FaceValidationError(ValueError):
    pass


class FaceEngineUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class FaceQuality:
    score: float
    brightness: float
    sharpness: float
    face_size: float


@dataclass(frozen=True)
class FaceMatch:
    employee: Employee | None
    similarity: float | None
    sample_id: str | None


@dataclass(frozen=True)
class LivenessResult:
    is_live: bool
    score: float
    model: str = "MiniFASNet-ensemble"


_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)


def detect_face_crops(frame: np.ndarray) -> list[np.ndarray]:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    boxes = _cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60),
    )
    crops = []
    height, width = frame.shape[:2]
    for x, y, face_width, face_height in boxes:
        margin_x, margin_y = int(face_width * 0.15), int(face_height * 0.15)
        x1, y1 = max(0, x - margin_x), max(0, y - margin_y)
        x2 = min(width, x + face_width + margin_x)
        y2 = min(height, y + face_height + margin_y)
        crop = frame[y1:y2, x1:x2]
        if crop.size:
            crops.append(crop)
    return crops


def assess_quality(face: np.ndarray) -> FaceQuality:
    gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
    brightness = float(gray.mean() / 255.0)
    brightness_score = max(0.0, 1.0 - abs(brightness - 0.5) / 0.5)
    laplacian_variance = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    sharpness_score = min(1.0, laplacian_variance / 500.0)
    face_size_score = min(1.0, min(face.shape[:2]) / 160.0)
    score = 0.30 * brightness_score + 0.40 * sharpness_score + 0.30 * face_size_score
    return FaceQuality(
        score=round(score, 4),
        brightness=round(brightness, 4),
        sharpness=round(laplacian_variance, 2),
        face_size=round(face_size_score, 4),
    )


def validate_enrollment_face(frame: np.ndarray) -> tuple[np.ndarray, FaceQuality]:
    faces = detect_face_crops(frame)
    if not faces:
        raise FaceValidationError("No face detected. Face the camera and try again.")
    if len(faces) > 1:
        raise FaceValidationError("Multiple faces detected. Only one employee may be enrolled at a time.")
    quality = assess_quality(faces[0])
    if quality.score < settings.face_min_quality:
        raise FaceValidationError(
            f"Face quality is too low ({quality.score:.2f}). Improve lighting, focus, and distance."
        )
    return faces[0], quality


def check_liveness(frame: np.ndarray) -> LivenessResult:
    if not settings.liveness_enabled:
        return LivenessResult(is_live=True, score=1.0, model="disabled")
    try:
        from deepface import DeepFace

        results = DeepFace.extract_faces(
            img_path=frame,
            detector_backend="opencv",
            enforce_detection=True,
            align=True,
            anti_spoofing=True,
        )
    except Exception as exc:
        raise FaceEngineUnavailable("Liveness analysis failed.") from exc
    if not results:
        raise FaceValidationError("No face detected for liveness analysis.")
    score = float(min(result.get("antispoof_score", 0.0) for result in results))
    is_live = all(bool(result.get("is_real", False)) for result in results)
    return LivenessResult(
        is_live=is_live and score >= settings.liveness_min_score,
        score=round(score, 4),
    )


def create_embedding(face: np.ndarray) -> np.ndarray:
    try:
        from deepface import DeepFace

        results = DeepFace.represent(
            img_path=face,
            model_name=MODEL_NAME,
            detector_backend="skip",
            enforce_detection=False,
            align=False,
            normalization="Facenet2018",
        )
    except Exception as exc:
        raise FaceEngineUnavailable("FaceNet embedding generation failed.") from exc
    if not results or len(results[0].get("embedding", [])) != EMBEDDING_SIZE:
        raise FaceEngineUnavailable("FaceNet returned an invalid embedding.")
    embedding = np.asarray(results[0]["embedding"], dtype=np.float32)
    norm = np.linalg.norm(embedding)
    if not np.isfinite(norm) or norm == 0:
        raise FaceEngineUnavailable("FaceNet returned a non-finite embedding.")
    return embedding / norm


def serialize_embedding(embedding: np.ndarray) -> bytes:
    return np.asarray(embedding, dtype=np.float32).tobytes()


def deserialize_embedding(data: bytes) -> np.ndarray:
    embedding = np.frombuffer(data, dtype=np.float32)
    if embedding.size != EMBEDDING_SIZE:
        raise FaceEngineUnavailable("Stored face embedding has an invalid size.")
    return embedding


def match_embedding(db: Session, candidate: np.ndarray) -> FaceMatch:
    rows = db.execute(
        select(FaceSample, Employee)
        .join(Employee, FaceSample.employee_id == Employee.id)
        .where(
            FaceSample.is_active.is_(True),
            FaceSample.embedding.is_not(None),
            Employee.status == "active",
            Employee.deleted_at.is_(None),
        )
    ).all()
    if not rows:
        return FaceMatch(employee=None, similarity=None, sample_id=None)

    valid_rows = []
    vectors = []
    for sample, employee in rows:
        try:
            vectors.append(deserialize_embedding(sample.embedding))
            valid_rows.append((sample, employee))
        except FaceEngineUnavailable:
            continue
    if not vectors:
        return FaceMatch(employee=None, similarity=None, sample_id=None)

    matcher = NearestNeighbors(n_neighbors=1, metric="cosine", algorithm="brute")
    matcher.fit(np.vstack(vectors))
    distances, indices = matcher.kneighbors(candidate.reshape(1, -1))
    similarity = float(1.0 - distances[0][0])
    sample, employee = valid_rows[int(indices[0][0])]
    if similarity < settings.face_match_threshold:
        return FaceMatch(employee=None, similarity=similarity, sample_id=sample.id)
    return FaceMatch(employee=employee, similarity=similarity, sample_id=sample.id)
