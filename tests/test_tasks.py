from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_create_task_returns_201_and_the_task():
    response = client.post("/tasks", json={"title": "Buy milk"})

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Buy milk"
    assert body["done"] is False
    assert isinstance(body["id"], int)


def test_created_task_appears_in_list():
    client.post("/tasks", json={"title": "Read book"})

    response = client.get("/tasks")

    assert response.status_code == 200
    titles = [task["title"] for task in response.json()]
    assert "Read book" in titles


def test_empty_title_is_rejected():
    response = client.post("/tasks", json={"title": ""})

    assert response.status_code == 422