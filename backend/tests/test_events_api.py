from datetime import datetime, timezone

from backend.models import DetectionEvent, Employee


def test_event_history_review_and_analytics(
    client,
    session_factory,
    operator_headers,
    auditor_headers,
):
    with session_factory() as session:
        employee = Employee(
            employee_code="EVT-001",
            full_name="Event Employee",
            status="active",
            biometric_consent_at=datetime.now(timezone.utc),
        )
        session.add(employee)
        session.flush()
        session.add_all(
            [
                DetectionEvent(
                    event_type="recognized",
                    employee_id=employee.id,
                    confidence=0.94,
                    review_status="resolved",
                ),
                DetectionEvent(event_type="intruder", confidence=0.21),
                DetectionEvent(event_type="spoof_attempt"),
            ]
        )
        session.commit()

    events = client.get("/api/v1/events", headers=auditor_headers)
    assert events.status_code == 200
    assert events.json()["total"] == 3
    intruder = next(item for item in events.json()["items"] if item["event_type"] == "intruder")

    auditor_review = client.patch(
        f"/api/v1/events/{intruder['id']}/review",
        headers=auditor_headers,
        json={"review_status": "resolved"},
    )
    assert auditor_review.status_code == 403

    operator_review = client.patch(
        f"/api/v1/events/{intruder['id']}/review",
        headers=operator_headers,
        json={"review_status": "resolved", "notes": "Checked"},
    )
    assert operator_review.status_code == 200

    summary = client.get("/api/v1/analytics/summary", headers=auditor_headers)
    assert summary.status_code == 200
    assert summary.json()["intruders_today"] == 2
    assert summary.json()["recognized_today"] == 1
    assert len(summary.json()["daily_trend"]) == 7
