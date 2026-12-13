
import pytest

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from jose import jwt

from app.main import app
from app.core.dependencies import Base, get_db
from app.core.config import settings


TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


@pytest.fixture
def client():

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def registered_user(client):

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 201

    return response.json()


@pytest.fixture
def user_token(client, registered_user):

    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


# TEST 1: Successful registration

def test_register_user(client):

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Riya",
            "email": "riya@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "riya@example.com"
    assert response.json()["role"] == "user"
    assert "password_hash" not in response.json()


# TEST 2: Duplicate email rejection

def test_duplicate_email(client, registered_user):

    response = client.post(
        "/api/auth/register",
        json={
            "name": "Another User",
            "email": "test@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 400


# TEST 3: Successful login

def test_successful_login(client, registered_user):

    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


# TEST 4: Incorrect password rejection

def test_incorrect_password(client, registered_user):

    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


# TEST 5: Invalid token rejection

def test_invalid_token(client):

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Bearer invalid.token.value"
        }
    )

    assert response.status_code == 401


# TEST 6: Expired token rejection

def test_expired_token(client, registered_user):

    expired_payload = {
        "sub": "1",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=10)
    }

    expired_token = jwt.encode(
        expired_payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {expired_token}"
        }
    )

    assert response.status_code == 401


# TEST 7: Normal user cannot access admin endpoint

def test_normal_user_cannot_access_admin(client, user_token):

    response = client.get(
        "/api/auth/admin-check",
        headers={
            "Authorization": f"Bearer {user_token}"
        }
    )

    assert response.status_code == 403
