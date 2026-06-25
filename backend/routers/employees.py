"""Employee lifecycle and face-sample enrollment endpoints."""

from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.config import settings
from backend.database import get_db
from backend.auth import get_current_user, require_roles
from backend.face_engine import (
    FaceEngineUnavailable,
    FaceValidationError,
    MODEL_NAME,
    check_liveness,
    create_embedding,
    serialize_embedding,
    validate_enrollment_face,
)
from backend.image_io import decode_upload, normalized_jpeg
from backend.models import AuditLog, Employee, FaceSample, User
from backend.schemas import (
    EmployeeCreate,
    EmployeeListResponse,
    EmployeeResponse,
    EmployeeStatus,
    EmployeeUpdate,
    FaceSampleResponse,
)


router = APIRouter(
    prefix="/api/v1/employees",
    tags=["Employees"],
    dependencies=[Depends(get_current_user)],
)


def _employee_or_404(db: Session, employee_id: UUID, include_deleted: bool = False) -> Employee:
    query = select(Employee).where(Employee.id == str(employee_id))
    if not include_deleted:
        query = query.where(Employee.deleted_at.is_(None))
    employee = db.scalar(query)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found.")
    return employee


def _audit(request: Request, action: str, entity_id: str, details: dict | None = None) -> AuditLog:
    user = getattr(request.state, "user", None)
    return AuditLog(
        actor_id=user.id if user else None,
        action=action,
        entity_type="employee",
        entity_id=entity_id,
        source_ip=request.client.host if request.client else None,
        details=details or {},
    )


def _duplicate_employee(db: Session, code: str | None, email: str | None, exclude_id: str | None = None):
    conditions = []
    if code:
        conditions.append(Employee.employee_code == code)
    if email:
        conditions.append(func.lower(Employee.email) == email.lower())
    if not conditions:
        return None
    query = select(Employee).where(or_(*conditions))
    if exclude_id:
        query = query.where(Employee.id != exclude_id)
    return db.scalar(query)


@router.post("", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(
    payload: EmployeeCreate,
    request: Request,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    email = str(payload.email).lower() if payload.email else None
    if _duplicate_employee(db, payload.employee_code, email):
        raise HTTPException(status_code=409, detail="Employee code or email already exists.")

    employee = Employee(
        employee_code=payload.employee_code,
        full_name=payload.full_name,
        email=email,
        department=payload.department,
        designation=payload.designation,
        biometric_consent_at=datetime.now(timezone.utc),
        biometric_consent_reference=payload.consent_reference,
    )
    db.add(employee)
    try:
        db.flush()
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail="Employee code or email already exists.") from exc
    db.add(_audit(request, "employee.created", employee.id, {"employee_code": employee.employee_code}))
    return employee


@router.get("", response_model=EmployeeListResponse)
def list_employees(
    search: str | None = Query(default=None, max_length=100),
    employee_status: EmployeeStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    filters = [Employee.deleted_at.is_(None)]
    if employee_status:
        filters.append(Employee.status == employee_status.value)
    if search:
        term = f"%{search.strip()}%"
        filters.append(
            or_(
                Employee.employee_code.ilike(term),
                Employee.full_name.ilike(term),
                Employee.department.ilike(term),
            )
        )

    total = db.scalar(select(func.count(Employee.id)).where(*filters)) or 0
    employees = db.scalars(
        select(Employee).where(*filters).order_by(Employee.full_name).limit(limit).offset(offset)
    ).all()
    return EmployeeListResponse(items=list(employees), total=total, limit=limit, offset=offset)


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: UUID, db: Session = Depends(get_db)):
    return _employee_or_404(db, employee_id)


@router.patch("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: UUID,
    payload: EmployeeUpdate,
    request: Request,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    employee = _employee_or_404(db, employee_id)
    changes = payload.model_dump(exclude_unset=True)
    if "email" in changes and changes["email"] is not None:
        changes["email"] = str(changes["email"]).lower()
    if "status" in changes and changes["status"] is not None:
        changes["status"] = changes["status"].value

    if _duplicate_employee(db, None, changes.get("email"), exclude_id=employee.id):
        raise HTTPException(status_code=409, detail="Employee email already exists.")
    for field, value in changes.items():
        setattr(employee, field, value)
    db.add(_audit(request, "employee.updated", employee.id, {"fields": sorted(changes)}))
    db.flush()
    return employee


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_employee(
    employee_id: UUID,
    request: Request,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    employee = _employee_or_404(db, employee_id)
    employee.status = "inactive"
    employee.deleted_at = datetime.now(timezone.utc)
    for sample in employee.face_samples:
        sample.is_active = False
    db.add(_audit(request, "employee.deactivated", employee.id))


@router.post(
    "/{employee_id}/face-samples",
    response_model=FaceSampleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def enroll_face_sample(
    employee_id: UUID,
    request: Request,
    file: UploadFile = File(...),
    is_primary: bool = False,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    employee = _employee_or_404(db, employee_id)
    if employee.status != "active":
        raise HTTPException(status_code=409, detail="Only active employees can be enrolled.")
    if employee.biometric_consent_at is None:
        raise HTTPException(status_code=409, detail="Biometric consent is not recorded.")

    frame, _contents = await decode_upload(file)
    try:
        liveness = check_liveness(frame)
        if not liveness.is_live:
            raise FaceValidationError(
                f"Possible presentation attack detected (liveness {liveness.score:.2f})."
            )
        face, quality = validate_enrollment_face(frame)
        embedding = create_embedding(face)
    except FaceValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except FaceEngineUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    image_data, checksum = normalized_jpeg(face)
    if db.scalar(select(FaceSample).where(FaceSample.image_checksum == checksum)):
        raise HTTPException(status_code=409, detail="This enrollment image already exists.")

    employee_dir = settings.known_faces_dir / employee.id
    employee_dir.mkdir(parents=True, exist_ok=True)
    sample_id = str(uuid4())
    image_path = employee_dir / f"{sample_id}.jpg"
    image_path.write_bytes(image_data)

    if is_primary:
        for existing in employee.face_samples:
            existing.is_primary = False
    sample = FaceSample(
        id=sample_id,
        employee_id=employee.id,
        storage_path=str(image_path),
        image_checksum=checksum,
        embedding=serialize_embedding(embedding),
        embedding_model=MODEL_NAME,
        quality_score=quality.score,
        liveness_score=liveness.score,
        liveness_model=liveness.model,
        is_primary=is_primary or not employee.face_samples,
    )
    db.add(sample)
    db.add(_audit(request, "face_sample.enrolled", employee.id, {"sample_id": sample.id}))
    try:
        db.flush()
    except Exception:
        Path(image_path).unlink(missing_ok=True)
        raise
    return sample


@router.get("/{employee_id}/face-samples", response_model=list[FaceSampleResponse])
def list_face_samples(employee_id: UUID, db: Session = Depends(get_db)):
    employee = _employee_or_404(db, employee_id)
    return db.scalars(
        select(FaceSample)
        .where(FaceSample.employee_id == employee.id, FaceSample.is_active.is_(True))
        .order_by(FaceSample.captured_at.desc())
    ).all()


@router.delete("/{employee_id}/face-samples/{sample_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_face_sample(
    employee_id: UUID,
    sample_id: UUID,
    request: Request,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    employee = _employee_or_404(db, employee_id)
    sample = db.scalar(
        select(FaceSample).where(
            FaceSample.id == str(sample_id),
            FaceSample.employee_id == employee.id,
            FaceSample.is_active.is_(True),
        )
    )
    if sample is None:
        raise HTTPException(status_code=404, detail="Face sample not found.")
    sample.is_active = False
    sample.is_primary = False
    Path(sample.storage_path).unlink(missing_ok=True)
    db.add(_audit(request, "face_sample.deleted", employee.id, {"sample_id": sample.id}))


@router.delete("/{employee_id}/biometrics", status_code=status.HTTP_204_NO_CONTENT)
def purge_employee_biometrics(
    employee_id: UUID,
    request: Request,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    employee = _employee_or_404(db, employee_id, include_deleted=True)
    purged = 0
    for sample in employee.face_samples:
        Path(sample.storage_path).unlink(missing_ok=True)
        sample.embedding = None
        sample.is_active = False
        sample.is_primary = False
        purged += 1
    db.add(_audit(request, "employee.biometrics_purged", employee.id, {"samples": purged}))
