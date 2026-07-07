import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.db.session import SessionLocal
from app.main import app
from app.models.user import User, UserRole
from app.workers.judge_worker import judge_submission


@pytest.fixture(autouse=True)
def clean_tables():
    db = SessionLocal()
    db.execute(
        text(
            "TRUNCATE TABLE users, problems, test_cases, submissions RESTART IDENTITY CASCADE"
        )
    )
    db.commit()
    db.close()
    yield


@pytest.fixture(autouse=True)
def mock_celery_delay(monkeypatch):
    monkeypatch.setattr(judge_submission, "delay", lambda *args, **kwargs: None)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def admin_token(client):
    client.post(
        "/auth/signup",
        json={"name": "Admin", "email": "admin@example.com", "password": "adminpass123"},
    )
    db = SessionLocal()
    user = db.query(User).filter(User.email == "admin@example.com").first()
    user.role = UserRole.ADMIN
    db.commit()
    db.close()

    login_resp = client.post(
        "/auth/login", json={"email": "admin@example.com", "password": "adminpass123"}
    )
    return login_resp.json()["access_token"]


@pytest.fixture
def user_token(client):
    client.post(
        "/auth/signup",
        json={"name": "Normal", "email": "normal@example.com", "password": "userpass123"},
    )
    login_resp = client.post(
        "/auth/login", json={"email": "normal@example.com", "password": "userpass123"}
    )
    return login_resp.json()["access_token"]
