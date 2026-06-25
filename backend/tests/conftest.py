import os

os.environ.setdefault("JWT_SECRET", "automated-test-secret-that-is-longer-than-thirty-two-characters")
os.environ.setdefault("LIVENESS_ENABLED", "false")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.auth import hash_password
from backend.database import Base, get_db
from backend.models import User
from backend.server import app


@pytest.fixture()
def session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as session:
        session.add_all(
            [
                User(
                    username="admin",
                    password_hash=hash_password("AdminPassword123!"),
                    full_name="Test Admin",
                    role="admin",
                ),
                User(
                    username="operator",
                    password_hash=hash_password("OperatorPassword123!"),
                    full_name="Test Operator",
                    role="operator",
                ),
                User(
                    username="auditor",
                    password_hash=hash_password("AuditorPassword123!"),
                    full_name="Test Auditor",
                    role="auditor",
                ),
            ]
        )
        session.commit()
    yield factory
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def client(session_factory):
    def override_db():
        session = session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _token(client, username, password):
    response = client.post(
        "/api/v1/auth/token",
        data={"username": username, "password": password},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture()
def admin_headers(client):
    return {"Authorization": f"Bearer {_token(client, 'admin', 'AdminPassword123!')}"}


@pytest.fixture()
def operator_headers(client):
    return {"Authorization": f"Bearer {_token(client, 'operator', 'OperatorPassword123!')}"}


@pytest.fixture()
def auditor_headers(client):
    return {"Authorization": f"Bearer {_token(client, 'auditor', 'AuditorPassword123!')}"}
