def test_protected_endpoint_requires_token(client):
    response = client.get("/api/v1/events")
    assert response.status_code == 401


def test_role_permissions(client, admin_headers, auditor_headers):
    created = client.post(
        "/api/v1/employees",
        headers=admin_headers,
        json={
            "employee_code": "SEC-001",
            "full_name": "Security Employee",
            "consent_confirmed": True,
            "consent_reference": "CONSENT-001",
        },
    )
    assert created.status_code == 201
    assert created.json()["biometric_consent_reference"] == "CONSENT-001"

    forbidden = client.post(
        "/api/v1/employees",
        headers=auditor_headers,
        json={
            "employee_code": "SEC-002",
            "full_name": "Forbidden Employee",
            "consent_confirmed": True,
        },
    )
    assert forbidden.status_code == 403
    assert client.get("/api/v1/employees", headers=auditor_headers).status_code == 200


def test_consent_is_mandatory(client, admin_headers):
    response = client.post(
        "/api/v1/employees",
        headers=admin_headers,
        json={
            "employee_code": "NO-CONSENT",
            "full_name": "No Consent",
            "consent_confirmed": False,
        },
    )
    assert response.status_code == 422


def test_security_headers(client):
    response = client.get("/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert "camera=(self)" in response.headers["permissions-policy"]
