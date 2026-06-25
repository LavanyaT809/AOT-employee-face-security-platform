"""Validated API contracts. Internal paths and biometric data are never exposed."""

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class EmployeeStatus(str, Enum):
    active = "active"
    inactive = "inactive"
    suspended = "suspended"


class EmployeeCreate(BaseModel):
    employee_code: str = Field(min_length=2, max_length=50, pattern=r"^[A-Za-z0-9_-]+$")
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr | None = None
    department: str | None = Field(default=None, max_length=100)
    designation: str | None = Field(default=None, max_length=100)
    consent_confirmed: bool
    consent_reference: str | None = Field(default=None, max_length=200)

    @field_validator("employee_code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("full_name", "department", "designation")
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        return value.strip() if value else value

    @field_validator("consent_confirmed")
    @classmethod
    def require_consent(cls, value: bool) -> bool:
        if not value:
            raise ValueError("Biometric consent must be confirmed before enrollment.")
        return value


class EmployeeUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    email: EmailStr | None = None
    department: str | None = Field(default=None, max_length=100)
    designation: str | None = Field(default=None, max_length=100)
    status: EmployeeStatus | None = None

    @field_validator("full_name", "department", "designation")
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        return value.strip() if value else value


class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    employee_code: str
    full_name: str
    email: EmailStr | None
    department: str | None
    designation: str | None
    status: EmployeeStatus
    created_at: datetime
    updated_at: datetime
    biometric_consent_at: datetime | None
    biometric_consent_reference: str | None


class EmployeeListResponse(BaseModel):
    items: list[EmployeeResponse]
    total: int
    limit: int
    offset: int


class FaceSampleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    employee_id: UUID
    image_checksum: str
    embedding_model: str | None
    quality_score: float | None
    liveness_score: float | None
    liveness_model: str | None
    is_primary: bool
    is_active: bool
    captured_at: datetime


class EventType(str, Enum):
    recognized = "recognized"
    intruder = "intruder"
    spoof_attempt = "spoof_attempt"
    no_face = "no_face"
    system_error = "system_error"


class ReviewStatus(str, Enum):
    new = "new"
    reviewed = "reviewed"
    resolved = "resolved"
    false_positive = "false_positive"


class EventReviewUpdate(BaseModel):
    review_status: ReviewStatus
    notes: str | None = Field(default=None, max_length=2000)


class DetectionEventResponse(BaseModel):
    id: UUID
    event_type: EventType
    employee_id: UUID | None
    employee_code: str | None
    employee_name: str | None
    camera_id: UUID | None
    confidence: float | None
    detected_at: datetime
    review_status: ReviewStatus
    reviewed_at: datetime | None
    notes: str | None
    has_evidence: bool
    camera_location: str | None
    notification_status: str
    notification_attempts: int
    notified_at: datetime | None


class DetectionEventListResponse(BaseModel):
    items: list[DetectionEventResponse]
    total: int
    limit: int
    offset: int


class TrendPoint(BaseModel):
    label: str
    total: int
    intruders: int
    recognized: int


class AnalyticsSummaryResponse(BaseModel):
    active_employees: int
    total_events: int
    intruders_today: int
    recognized_today: int
    pending_review: int
    daily_trend: list[TrendPoint]
    hourly_trend: list[TrendPoint]


class UserRole(str, Enum):
    admin = "admin"
    operator = "operator"
    auditor = "auditor"


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    username: str
    full_name: str
    role: UserRole
    is_active: bool
    last_login_at: datetime | None


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=80, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=12, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    role: UserRole

    @field_validator("password")
    @classmethod
    def strong_password(cls, value: str) -> str:
        categories = (
            any(char.islower() for char in value),
            any(char.isupper() for char in value),
            any(char.isdigit() for char in value),
            any(not char.isalnum() for char in value),
        )
        if not all(categories):
            raise ValueError("Password must include upper, lower, number, and special characters.")
        return value


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    actor_id: UUID | None
    action: str
    entity_type: str
    entity_id: UUID | None
    source_ip: str | None
    details: dict
    created_at: datetime
