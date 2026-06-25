"""Persistent security-event history, evidence review, and analytics."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from backend.config import settings
from backend.auth import get_current_user, require_roles
from backend.database import get_db
from backend.models import AuditLog, DetectionEvent, Employee, User
from backend.schemas import (
    AnalyticsSummaryResponse,
    DetectionEventListResponse,
    DetectionEventResponse,
    EventReviewUpdate,
    EventType,
    ReviewStatus,
    TrendPoint,
)


router = APIRouter(
    prefix="/api/v1",
    tags=["Security events"],
    dependencies=[Depends(get_current_user)],
)


def _event_response(event: DetectionEvent) -> DetectionEventResponse:
    return DetectionEventResponse(
        id=event.id,
        event_type=event.event_type,
        employee_id=event.employee_id,
        employee_code=event.employee.employee_code if event.employee else None,
        employee_name=event.employee.full_name if event.employee else None,
        camera_id=event.camera_id,
        confidence=event.confidence,
        detected_at=event.detected_at,
        review_status=event.review_status,
        reviewed_at=event.reviewed_at,
        notes=event.notes,
        has_evidence=bool(event.evidence_path),
        camera_location=event.camera_location,
        notification_status=event.notification_status,
        notification_attempts=event.notification_attempts,
        notified_at=event.notified_at,
    )


def _event_or_404(db: Session, event_id: UUID) -> DetectionEvent:
    event = db.scalar(
        select(DetectionEvent)
        .options(selectinload(DetectionEvent.employee))
        .where(DetectionEvent.id == str(event_id))
    )
    if event is None:
        raise HTTPException(status_code=404, detail="Security event not found.")
    return event


@router.get("/events", response_model=DetectionEventListResponse)
def list_events(
    event_type: EventType | None = None,
    review_status: ReviewStatus | None = None,
    employee_id: UUID | None = None,
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    filters = []
    if event_type:
        filters.append(DetectionEvent.event_type == event_type.value)
    if review_status:
        filters.append(DetectionEvent.review_status == review_status.value)
    if employee_id:
        filters.append(DetectionEvent.employee_id == str(employee_id))

    total = db.scalar(select(func.count(DetectionEvent.id)).where(*filters)) or 0
    events = db.scalars(
        select(DetectionEvent)
        .options(selectinload(DetectionEvent.employee))
        .where(*filters)
        .order_by(DetectionEvent.detected_at.desc())
        .limit(limit)
        .offset(offset)
    ).all()
    return DetectionEventListResponse(
        items=[_event_response(event) for event in events],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/events/{event_id}", response_model=DetectionEventResponse)
def get_event(event_id: UUID, db: Session = Depends(get_db)):
    return _event_response(_event_or_404(db, event_id))


@router.patch("/events/{event_id}/review", response_model=DetectionEventResponse)
def review_event(
    event_id: UUID,
    payload: EventReviewUpdate,
    request: Request,
    operator: User = Depends(require_roles("admin", "operator")),
    db: Session = Depends(get_db),
):
    event = _event_or_404(db, event_id)
    event.review_status = payload.review_status.value
    event.notes = payload.notes.strip() if payload.notes else None
    event.reviewed_at = datetime.now(timezone.utc)
    db.add(
        AuditLog(
            actor_id=operator.id,
            action="detection_event.reviewed",
            entity_type="detection_event",
            entity_id=event.id,
            source_ip=request.client.host if request.client else None,
            details={"review_status": event.review_status},
        )
    )
    db.flush()
    return _event_response(event)


@router.get("/events/{event_id}/evidence", response_class=FileResponse)
def get_event_evidence(event_id: UUID, db: Session = Depends(get_db)):
    event = _event_or_404(db, event_id)
    if not event.evidence_path:
        raise HTTPException(status_code=404, detail="This event has no evidence image.")
    path = Path(event.evidence_path).resolve()
    evidence_root = settings.evidence_dir.resolve()
    if not path.is_relative_to(evidence_root) or not path.is_file():
        raise HTTPException(status_code=404, detail="Evidence image is unavailable.")
    return FileResponse(path, media_type="image/jpeg", filename=f"event-{event.id}.jpg")


@router.get("/analytics/summary", response_model=AnalyticsSummaryResponse)
def analytics_summary(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    seven_days_ago = today - timedelta(days=6)

    active_employees = db.scalar(
        select(func.count(Employee.id)).where(
            Employee.status == "active", Employee.deleted_at.is_(None)
        )
    ) or 0
    total_events = db.scalar(select(func.count(DetectionEvent.id))) or 0
    intruders_today = db.scalar(
        select(func.count(DetectionEvent.id)).where(
            DetectionEvent.event_type.in_(("intruder", "spoof_attempt")),
            DetectionEvent.detected_at >= today,
        )
    ) or 0
    recognized_today = db.scalar(
        select(func.count(DetectionEvent.id)).where(
            DetectionEvent.event_type == "recognized", DetectionEvent.detected_at >= today
        )
    ) or 0
    pending_review = db.scalar(
        select(func.count(DetectionEvent.id)).where(
            DetectionEvent.event_type.in_(("intruder", "spoof_attempt")),
            DetectionEvent.review_status == "new",
        )
    ) or 0
    recent_events = db.scalars(
        select(DetectionEvent).where(DetectionEvent.detected_at >= seven_days_ago)
    ).all()

    daily = {}
    for day_offset in range(7):
        day = seven_days_ago + timedelta(days=day_offset)
        daily[day.date().isoformat()] = {"total": 0, "intruders": 0, "recognized": 0}
    hourly = {hour: {"total": 0, "intruders": 0, "recognized": 0} for hour in range(24)}
    for event in recent_events:
        detected_at = event.detected_at
        if detected_at.tzinfo is None:
            detected_at = detected_at.replace(tzinfo=timezone.utc)
        day_key = detected_at.date().isoformat()
        if day_key in daily:
            daily[day_key]["total"] += 1
            if event.event_type in {"intruder", "spoof_attempt"}:
                daily[day_key]["intruders"] += 1
            if event.event_type == "recognized":
                daily[day_key]["recognized"] += 1
        if detected_at >= today:
            hour_data = hourly[detected_at.hour]
            hour_data["total"] += 1
            if event.event_type in {"intruder", "spoof_attempt"}:
                hour_data["intruders"] += 1
            if event.event_type == "recognized":
                hour_data["recognized"] += 1

    return AnalyticsSummaryResponse(
        active_employees=active_employees,
        total_events=total_events,
        intruders_today=intruders_today,
        recognized_today=recognized_today,
        pending_review=pending_review,
        daily_trend=[TrendPoint(label=key, **counts) for key, counts in daily.items()],
        hourly_trend=[
            TrendPoint(label=f"{hour:02d}:00", **counts) for hour, counts in hourly.items()
        ],
    )
