import pytest
from fastapi.testclient import TestClient

from app.main import app, habits

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_habits():
    habits.clear()
    yield


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_habit():
    response = client.post("/habits", json={"name": "Drink Water",
                                             "description": "2 liters"})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Drink Water"
    assert "id" in data
    assert data["completions"] == []


def test_get_habits():
    client.post("/habits", json={"name": "Read a book"})
    response = client.get("/habits")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_complete_habit():
    create_resp = client.post("/habits", json={"name": "Run"})
    habit_id = create_resp.json()["id"]

    response = client.post(f"/habits/{habit_id}/complete")
    assert response.status_code == 200
    assert len(response.json()["completions"]) == 1


def test_delete_habit():
    create_resp = client.post("/habits", json={"name": "Meditate"})
    habit_id = create_resp.json()["id"]

    response = client.delete(f"/habits/{habit_id}")
    assert response.status_code == 204

    get_resp = client.get(f"/habits/{habit_id}")
    assert get_resp.status_code == 404


def test_get_nonexistent_habit():
    response = client.get("/habits/fake-id")
    assert response.status_code == 404
