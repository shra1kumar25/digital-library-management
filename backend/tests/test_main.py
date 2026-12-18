import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.dependencies import get_db
from app.db.session import Base
from app.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)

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
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_docs_endpoint(client):
    response = client.get("/docs")
    assert response.status_code == 200


def test_unauthorized_books_access(client):
    response = client.get("/books/")
    assert response.status_code == 401


def test_register_login_and_authenticated_books(client):
    registration = client.post(
        "/auth/register",
        json={
            "full_name": "Test Student",
            "email": "test@example.com",
            "password": "TestPass123",
        },
    )

    assert registration.status_code == 201
    assert registration.json()["email"] == "test@example.com"
    assert registration.json()["role"] == "student"

    login = client.post(
        "/auth/login",
        data={
            "username": "test@example.com",
            "password": "TestPass123",
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    books = client.get(
        "/books/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert books.status_code == 200
    assert books.json() == []


def test_duplicate_registration(client):
    user = {
        "full_name": "Test Student",
        "email": "duplicate@example.com",
        "password": "TestPass123",
    }

    first = client.post("/auth/register", json=user)
    second = client.post("/auth/register", json=user)

    assert first.status_code == 201
    assert second.status_code == 409
