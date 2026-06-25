"""Environment-based configuration for the backend.

Secrets must be supplied through environment variables and are never committed.
"""

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
load_dotenv(PROJECT_DIR / ".env")


def _split_csv(value: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in value.split(",") if item.strip())


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "AOT Security Platform")
    app_environment: str = os.getenv("APP_ENVIRONMENT", "development")
    cors_origins: tuple[str, ...] = _split_csv(
        os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    )
    known_faces_dir: Path = Path(
        os.getenv("KNOWN_FACES_DIR", str(PROJECT_DIR / "known_faces"))
    ).resolve()
    evidence_dir: Path = Path(
        os.getenv("EVIDENCE_DIR", str(PROJECT_DIR / "storage" / "events"))
    ).resolve()
    smtp_host: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port: int = int(os.getenv("SMTP_PORT", "465"))
    smtp_username: str = os.getenv("SMTP_USERNAME", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    alert_recipient: str = os.getenv("ALERT_RECIPIENT", "")
    database_url: str = os.getenv(
        "DATABASE_URL", f"sqlite:///{(BASE_DIR / 'aot_security.db').as_posix()}"
    )
    max_upload_bytes: int = int(os.getenv("MAX_UPLOAD_BYTES", str(5 * 1024 * 1024)))
    face_min_quality: float = float(os.getenv("FACE_MIN_QUALITY", "0.45"))
    face_match_threshold: float = float(os.getenv("FACE_MATCH_THRESHOLD", "0.70"))
    alert_cooldown_seconds: int = int(os.getenv("ALERT_COOLDOWN_SECONDS", "30"))
    notification_max_attempts: int = int(os.getenv("NOTIFICATION_MAX_ATTEMPTS", "3"))
    notification_retry_seconds: float = float(os.getenv("NOTIFICATION_RETRY_SECONDS", "2"))
    jwt_secret: str = os.getenv("JWT_SECRET", "")
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = int(os.getenv("ACCESS_TOKEN_MINUTES", "30"))
    liveness_enabled: bool = os.getenv("LIVENESS_ENABLED", "true").lower() == "true"
    liveness_min_score: float = float(os.getenv("LIVENESS_MIN_SCORE", "0.80"))
    liveness_spoof_min_confidence: float = float(
        os.getenv("LIVENESS_SPOOF_MIN_CONFIDENCE", "0.90")
    )
    liveness_confirmation_frames: int = int(os.getenv("LIVENESS_CONFIRMATION_FRAMES", "3"))
    spoof_event_cooldown_seconds: int = int(os.getenv("SPOOF_EVENT_COOLDOWN_SECONDS", "30"))

    @property
    def email_alerts_enabled(self) -> bool:
        return bool(self.smtp_username and self.smtp_password and self.alert_recipient)


settings = Settings()
settings.known_faces_dir.mkdir(parents=True, exist_ok=True)
settings.evidence_dir.mkdir(parents=True, exist_ok=True)
