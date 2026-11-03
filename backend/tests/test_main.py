from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_get_books():
    response = client.get("/books")

    assert response.status_code == 200
    assert response.json()["total_books"] == 2


def test_books_data():
    response = client.get("/books")

    books = response.json()["books"]

    assert len(books) == 2
    assert books[0]["title"] == "Python Programming"
    assert books[1]["title"] == "Clean Code"
