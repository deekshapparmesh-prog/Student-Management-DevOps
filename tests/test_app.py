import pytest
import database
from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a separate temporary database for testing
    test_db = tmp_path / "test_students.db"
    monkeypatch.setattr(database, "DATABASE", str(test_db))

    database.create_table()

    app.config.update(TESTING=True)

    with app.test_client() as client:
        yield client


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_add_student(client):
    response = client.post(
        "/add",
        data={
            "name": "Rahul",
            "email": "rahul@example.com",
            "course": "Computer Science",
            "year": "2"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Student added successfully!" in response.data
    assert b"Rahul" in response.data


def test_invalid_year(client):
    response = client.post(
        "/add",
        data={
            "name": "Anita",
            "email": "anita@example.com",
            "course": "Computer Science",
            "year": "8"
        },
        follow_redirects=True
    )

    assert b"Year must be between 1 and 5." in response.data