"""FastAPI entry point for the AOT security platform."""

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
import numpy as np

from .config import settings
from .database import database_is_available, get_db
from .detection import detect_intruder
from .auth import require_roles
from .models import User
from .image_io import decode_upload
from .notifications import queue_owner_alert
from .routers.employees import router as employees_router
from .routers.events import router as events_router
from .routers.auth import router as auth_router
from sqlalchemy.orm import Session


app = FastAPI(
    title=settings.app_name,
    version="0.3.0",
    description="Employee face enrollment and security event detection API.",
    docs_url="/docs" if settings.app_environment != "production" else None,
    redoc_url="/redoc" if settings.app_environment != "production" else None,
    openapi_url="/openapi.json" if settings.app_environment != "production" else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(employees_router)
app.include_router(events_router)
app.include_router(auth_router)


async def _decode_image(file: UploadFile) -> np.ndarray:
    frame, _contents = await decode_upload(file)
    return frame


@app.get("/health", tags=["Operations"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.app_name,
        "environment": settings.app_environment,
    }


@app.get("/ready", tags=["Operations"])
def readiness_check():
    if not database_is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        )
    if len(settings.jwt_secret) < 32:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured.",
        )
    return {"status": "ready", "database": "available", "authentication": "configured"}


@app.post("/detect-face", tags=["Detection"])
async def detect_face_api(
    file: UploadFile = File(...),
    camera_location: str = Form("Main Entrance"),
    _operator: User = Depends(require_roles("admin", "operator")),
    db: Session = Depends(get_db),
):
    frame = await _decode_image(file)
    location = camera_location.strip()[:200] or "Unspecified"
    result = detect_intruder(frame, db, location)
    notification_path = result.pop("_notification_path", None)
    if notification_path and result.get("event_id"):
        db.commit()
        queue_owner_alert(result["event_id"], notification_path)
    return result


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(self), microphone=(), geolocation=()"
    response.headers["Cache-Control"] = "no-store"
    return response
