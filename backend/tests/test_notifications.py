from datetime import datetime, timezone

from backend.models import DetectionEvent
from backend.notifications import _build_message


def test_owner_alert_contains_event_context_and_photo(tmp_path):
    evidence = tmp_path / "intruder.jpg"
    evidence.write_bytes(b"fake-jpeg-data")
    event = DetectionEvent(
        id=42,
        event_type="intruder",
        detected_at=datetime(2026, 6, 22, 10, 30, tzinfo=timezone.utc),
        camera_location="Warehouse Gate",
    )

    message = _build_message(event, evidence)

    body = message.get_body(preferencelist=("plain",)).get_content()
    assert "Event ID: 42" in body
    assert "Warehouse Gate" in body
    assert "2026-06-22T10:30:00+00:00" in body
    assert message.iter_attachments().__next__().get_filename() == "intruder.jpg"
