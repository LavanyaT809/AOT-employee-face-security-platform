"""Authentication and administrator-managed user accounts."""

from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.auth import (
    authenticate_user,
    create_access_token,
    get_current_user,
    hash_password,
    require_roles,
)
from backend.database import get_db
from backend.models import AuditLog, User
from backend.schemas import AuditLogResponse, TokenResponse, UserCreate, UserResponse


router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/token", response_model=TokenResponse)
def login(
    request: Request,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
):
    user = authenticate_user(db, form.username, form.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user.last_login_at = datetime.now(timezone.utc)
    token, expires_in = create_access_token(user)
    db.add(
        AuditLog(
            actor_id=user.id,
            action="auth.login",
            entity_type="user",
            entity_id=user.id,
            source_ip=request.client.host if request.client else None,
            details={},
        )
    )
    return TokenResponse(access_token=token, expires_in=expires_in)


@router.get("/me", response_model=UserResponse)
def current_user(user: Annotated[User, Depends(get_current_user)]):
    return user


@router.get("/users", response_model=list[UserResponse])
def list_users(
    _admin: Annotated[User, Depends(require_roles("admin"))],
    db: Annotated[Session, Depends(get_db)],
):
    return db.scalars(select(User).order_by(User.username)).all()


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    request: Request,
    admin: Annotated[User, Depends(require_roles("admin"))],
    db: Annotated[Session, Depends(get_db)],
):
    username = payload.username.lower()
    if db.scalar(select(User).where(func.lower(User.username) == username)):
        raise HTTPException(status_code=409, detail="Username already exists.")
    user = User(
        username=username,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role=payload.role.value,
    )
    db.add(user)
    db.flush()
    db.add(
        AuditLog(
            actor_id=admin.id,
            action="user.created",
            entity_type="user",
            entity_id=user.id,
            source_ip=request.client.host if request.client else None,
            details={"role": user.role},
        )
    )
    return user


@router.get("/audit-logs", response_model=list[AuditLogResponse])
def list_audit_logs(
    _reviewer: Annotated[User, Depends(require_roles("admin", "auditor"))],
    db: Annotated[Session, Depends(get_db)],
    limit: int = 100,
):
    safe_limit = max(1, min(limit, 500))
    return db.scalars(
        select(AuditLog).order_by(AuditLog.created_at.desc()).limit(safe_limit)
    ).all()
