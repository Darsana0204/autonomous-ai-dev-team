
import pytest
from fastapi.testclient import TestClient

from app import app
from app.models import User
from app.security import crypt_context
from app.database import SessionLocal


@pytest.fixture(autouse=True)
def clean_database():
    db = SessionLocal()
    try:
        db.query(User).delete()
        db.commit()
        yield
        db.query(User).delete()
        db.commit()
    finally:
        db.close()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def user_data_valid():
    return {
        "email": "test@example.com",
        "password": "password123"
    }


@pytest.fixture
def user_data_invalid_email():
    return {
        "email": "invalid-email",
        "password": "password123"
    }


@pytest.fixture
def user_data_missing_password():
    return {
        "email": "test@example.com"
    }


@pytest.fixture
def user_data_duplicate_email():
    db = SessionLocal()
    try:
        user = User(
            email="test@example.com",
            hashed_password=crypt_context.hash("password123")
        )
        db.add(user)
        db.commit()
    finally:
        db.close()

    return {
        "email": "test@example.com",
        "password": "password123"
    }


@pytest.fixture
def user_data_invalid_password():
    return {
        "email": "test@example.com",
        "password": "short"
    }


def test_successful_registration(client, user_data_valid):
    response = client.post("/users", json=user_data_valid)

    assert response.status_code == 201
    assert response.json()["email"] == user_data_valid["email"]


def test_invalid_email(client, user_data_invalid_email):
    response = client.post("/users", json=user_data_invalid_email)

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid email format"


def test_missing_password(client, user_data_missing_password):
    response = client.post("/users", json=user_data_missing_password)

    assert response.status_code == 400
    assert response.json()["detail"] == "Password is required"


def test_duplicate_email(client, user_data_duplicate_email):
    response = client.post("/users", json=user_data_duplicate_email)

    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_invalid_password(client, user_data_invalid_password):
    response = client.post("/users", json=user_data_invalid_password)

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Password must be at least 8 characters long"
    )
