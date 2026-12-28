import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.database import Base, get_db


@pytest.fixture
def client():

    engine = create_engine(
        "sqlite://",
        connect_args={
            "check_same_thread": False
        },
        poolclass=StaticPool
    )

    TestSession = sessionmaker(bind=engine)

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestSession()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = (
        override_get_db
    )

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    engine.dispose()


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_event(client):

    event = {
        "host": "TEST-PC",
        "event_type": "file_modified",
        "file_path": "lab_files/test.txt",
        "extension": ".txt"
    }

    response = client.post(
        "/events",
        json=event
    )

    assert response.status_code == 201
    assert response.json()["id"] > 0


def test_get_events(client):

    client.post(
        "/events",
        json={
            "host": "TEST-PC",
            "event_type": "file_created",
            "file_path": "test.txt"
        }
    )

    response = client.get("/events")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_invalid_event(client):

    response = client.post(
        "/events",
        json={"host": "TEST-PC"}
    )

    assert response.status_code == 422


def test_stats(client):

    client.post(
        "/events",
        json={
            "host": "TEST-PC",
            "event_type": "file_modified",
            "file_path": "test.txt"
        }
    )

    response = client.get("/events/stats")

    assert response.status_code == 200
    assert response.json()["total_events"] == 1
    assert response.json()["total_hosts"] == 1