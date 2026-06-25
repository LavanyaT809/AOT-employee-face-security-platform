"""Asynchronous owner alerts for locally deployed security events.

The local demo uses a small in-process worker. Production should put these jobs
on a durable queue such as Amazon SQS and deliver them through Amazon SES.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path
import smtplib
import time

from .config import settings
from .database import SessionLocal
from .models import DetectionEvent


_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="owner-alert")


def _build_message(event: DetectionEvent, evidence_path: Path) -> EmailMessage:
    message = EmailMessage()
    message["Subject"] = f"Security alert: {event.event_type.replace('_', ' ').title()}"
    message["From"] = settings.smtp_username
    message["To"] = settings.alert_recipient
    detected_at = event.detected_at.isoformat() if event.detected_at else "unknown"
    message.set_content(
        "An unauthorized security event was detected.\n\n"
        f"Event ID: {event.id}\n"
        f"Type: {event.event_type}\n"
        f"Time (UTC): {detected_at}\n"
        f"Camera location: {event.camera_location or 'Unspecified'}\n\n"
        "Review the protected event dashboard for further action."
    )
    message.add_attachment(
        evidence_path.read_bytes(),
        maintype="image",
        subtype="jpeg",
        filename=evidence_path.name,
    )
    return message


def _deliver(event_id: int, evidence_path: str) -> None:
    last_error = ""
    for attempt in range(1, settings.notification_max_attempts + 1):
        with SessionLocal() as db:
            event = db.get(DetectionEvent, event_id)
            if event is None:
                return
            event.notification_attempts = attempt
            try:
                path = Path(evidence_path)
                message = _build_message(event, path)
                with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port) as smtp:
                    smtp.login(settings.smtp_username, settings.smtp_password)
                    smtp.send_message(message)
                event.notification_status = "sent"
                event.notification_error = None
                event.notified_at = datetime.now(timezone.utc)
                db.commit()
                return
            except (OSError, smtplib.SMTPException) as exc:
                last_error = str(exc)[:1000]
                event.notification_status = "failed"
                event.notification_error = last_error
                db.commit()
        if attempt < settings.notification_max_attempts:
            time.sleep(settings.notification_retry_seconds * (2 ** (attempt - 1)))


def queue_owner_alert(event_id: int, evidence_path: str) -> bool:
    """Queue an alert without delaying the camera API response."""
    if not settings.email_alerts_enabled:
        return False
    _executor.submit(_deliver, event_id, evidence_path)
    return True
