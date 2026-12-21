import pytest
from fastapi.testclient import TestClient
from app import main
from app.auth import get_claims
from app.main import app,find_task,TaskNotFoundError

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_state():
    main.tasks.clear()  # empty the list
    main.next_id = 1  # back to the starting id


def test_create_task_returns_201_and_the_task():
    response = client.post("/tasks", json={"title": "Buy milk"})

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Buy milk"
    assert body["done"] is False
    assert isinstance(body["id"], int)


def test_create_task_returns_422_and_the_task():
    response = client.post("/tasks", json={"title": "Buy"})

    assert response.status_code == 422


def test_created_task_appears_in_list():
    client.post("/tasks", json={"title": "Read book"})

    response = client.get("/tasks")

    assert response.status_code == 200
    titles = [task["title"] for task in response.json()]
    assert "Read book" in titles


def test_empty_title_is_rejected():
    response = client.post("/tasks", json={"title": ""})

    assert response.status_code == 422


def test_get_task_by_id_returns_the_task():
    created = client.post("/tasks", json={"title": "Call bank"}).json()
    task_id = created["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Call bank"


def test_get_missing_task_returns_404():
    response = client.get("/tasks/302")

    assert response.status_code == 404


def test_delete_task_returns_success():
    created = client.post("/tasks", json={"title": "Call bank"}).json()
    task_id = created["id"]

    response = client.delete(f"/tasks/{task_id}")
    # print(repr(response.text))
    assert response.status_code == 204


def test_new_task_after_delete_gets_unique_id():
    created = client.post("/tasks", json={"title": "Call bank"}).json()
    a_task_id = created["id"]

    created = client.post("/tasks", json={"title": "Call so bank"}).json()
    b_task_id = created["id"]
    response = client.delete(f"/tasks/{a_task_id}")

    created = client.post("/tasks", json={"title": "Call so not bank"}).json()
    c_task_id = created["id"]

    assert c_task_id != b_task_id

    assert response.status_code == 204


def test_patch_marks_task_done_and_keeps_title():
    created = client.post("/tasks", json={"title": "Pay rent"}).json()
    task_id = created["id"]

    response = client.patch(f"/tasks/{task_id}", json={"done": True})

    body = response.json()
    assert response.status_code == 200
    assert body["done"] is True
    assert body["title"] == "Pay rent"


def test_patch_marks_task_done_and_change_title():
    created = client.post("/tasks", json={"title": "Pay rent"}).json()
    task_id = created["id"]

    response = client.patch(f"/tasks/{task_id}", json={"title": "Do not change rent"})

    assert response.status_code == 200
    body = response.json()
    assert body["done"] is False
    assert body["title"] == "Do not change rent"


def test_patch_with_blank_title_is_rejected():
    created = client.post("/tasks", json={"title": "Pay rent"}).json()
    task_id = created["id"]

    response = client.patch(f"/tasks/{task_id}", json={"title": ""})

    assert response.status_code == 422
    body = response.json()
    assert response.json()["detail"][0]["loc"] == ["body", "title"]

    unchanged = client.get(f"/tasks/{task_id}").json()
    assert unchanged["title"] == "Pay rent"


def test_patch_with_missing_id_rejected():

    response = client.patch(f"/tasks/999", json={"id": None})

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_patch_with_422_rejected():

    response = client.post("/tasks", json={"title": "Pay"})

    assert response.status_code == 422
    # assert response.json() == {"detail": "Task not found"}
    # print(json.dumps(response.json(), indent=2))


def test_patch_title_shorter_than_5_is_rejected():
    created = client.post("/tasks", json={"title": "Pay rent"}).json()
    task_id = created["id"]

    response = client.patch(f"/tasks/{task_id}", json={"title": "Buy"})

    assert response.status_code == 422


def test_list_starts_empty():
    response = client.get("/tasks")
    assert response.json() == []


def test_filter_done_true_returns_only_finished():
    client.post("/tasks", json={"title": "Pay Rent", "done": True})
    client.post("/tasks", json={"title": "Buy Milk", "done": False})

    response = client.get("/tasks?done=true")

    assert response.status_code == 200
    titles = [task["title"] for task in response.json()]

    assert titles == ["Pay Rent"]


def test_filter_done_false_returns_only_unfinished():
    client.post("/tasks", json={"title": "Pay Rent", "done": True})
    client.post("/tasks", json={"title": "Buy Milk", "done": False})

    response = client.get("/tasks?done=false")

    assert response.status_code == 200
    titles = [task["title"] for task in response.json()]

    assert titles == ["Buy Milk"]


def test_filter_with_invalid_value_is_rejected():
    client.post("/tasks", json={"title": "Pay Rent", "done": True})
    client.post("/tasks", json={"title": "Buy Milk", "done": False})

    response = client.get("/tasks?done=maybe")

    assert response.status_code == 422



def test_get_missing_task_logs_warning(caplog):
    response = client.get("/tasks/99")

    assert response.status_code == 404
    assert "Task 99 not found" in caplog.text    


def test_unexpected_error_returns_clean_500(caplog, monkeypatch):
    def broken(task_id):
        raise ZeroDivisionError("boom")
    monkeypatch.setattr("app.main.find_task", broken)

    safe_client = TestClient(app, raise_server_exceptions=False)
    response = safe_client.get("/tasks/1")

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal Server Error"}
    assert "Unhandled error on GET /tasks/1" in caplog.text

def test_find_task_returns_the_matching_task():
    created = client.post("/tasks", json={"title": "Buy milk"}).json()
    found = find_task(created["id"])
    assert found.title == "Buy milk"

def test_find_task_raises_when_missing():
    with pytest.raises(TaskNotFoundError):
        find_task(99)  


def test_duplicate_title_returns_409():
    client.post("/tasks", json={"title": "Buy milk"})

    response = client.post("/tasks", json={"title": "Buy milk"})

    assert response.status_code == 409
    assert response.json() == {"detail": "A task with this title already exists"}


def test_duplicate_title_ignores_case():
    client.post("/tasks", json={"title": "Buy milk"})

    response = client.post("/tasks", json={"title": "buy milk"})   # same words, different case

    assert response.status_code == 409   

def test_patch_to_duplicate_title_returns_409():
    client.post("/tasks", json={"title": "Buy milk"})
    created = client.post("/tasks", json={"title": "Call bank"}).json()

    response = client.patch(f"/tasks/{created['id']}", json={"title": "Buy milk"})

    assert response.status_code == 409    


def test_patch_update_completedtask_returns_409():
    created = client.post("/tasks", json={"title": "Buy milk"}).json()
    task_completion = client.patch(f"/tasks/{created['id']}", json={"done": True}).json()

    response = client.patch(f"/tasks/{task_completion['id']}", json={"title": "Buy milk"})

    assert response.status_code == 409     
    assert response.json() == {"detail": "Completed tasks cannot be changed"}


def test_list_tasks_without_token_returns_401():
    app.dependency_overrides.clear()          # remove the fake, so it's like a real request
    response = client.get("/tasks")
    assert response.status_code == 401    


def test_create_task_with_read_only_role_returns_403():
    app.dependency_overrides[get_claims] = lambda: {"appid": "reader-app", "roles": ["Tasks.Read"]}
    response = client.post("/tasks", json={"title": "Should be blocked"})
    assert response.status_code == 403
    assert response.json() == {"detail": "Insufficient permissions"}


def test_list_tasks_without_token_returns_200():
    # app.dependency_overrides.clear()          # remove the fake, so it's like a real request
    response = client.get("/tasks")
    assert response.status_code == 200            