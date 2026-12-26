from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from backend.main import Recurrence, Task, app, goals, tasks
from backend.tests.test_goals import goal_factory


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_data():
    goals.clear()
    tasks.clear()
    yield
    goals.clear()
    tasks.clear()


@pytest.fixture
def task_factory():
    def create_task(
        task_id=1,
        goal_id=1,
        title="Implement API",
        priority=2,
        estimated_min=60,
        recurrence="weekly",
    ):
        task = Task(
            id=task_id,
            goal_id=goal_id,
            title=title,
            priority=priority,
            estimated_min=estimated_min,
            recurrence=recurrence,
            created_at=datetime.now(timezone.utc),
            is_active=True,
        )
        tasks.append(task)
        return task

    return create_task



@pytest.mark.parametrize("priority", [1, 3])
def test_create_task_returns_201_when_goal_exists(client, priority):
    goal_response = client.post(
        "/goals",
        json={"title": "Learn System Design", "description": "Master distributed systems"},
    )
    goal_id = goal_response.json()["id"]
    payload = {
        "goal_id": goal_id,
        "title": "Implement API",
        "priority": priority,
        "estimated_min": 60,
        "recurrence": "weekly",
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 201

    data = response.json()
    created_task = Task.model_validate(data)
    assert created_task.goal_id == payload["goal_id"]
    assert created_task.title == payload["title"]
    assert created_task.priority == payload["priority"]
    assert created_task.estimated_min == payload["estimated_min"]
    assert data["recurrence"] == payload["recurrence"]
    assert created_task.recurrence == Recurrence(payload["recurrence"])
    assert type(created_task.id) is int and created_task.id > 0
    assert isinstance(created_task.created_at, datetime)
    assert created_task.is_active is True
    assert len(tasks) == 1


def test_create_task_returns_404_when_goal_does_not_exist(client):
    payload = {
        "goal_id": 999,
        "title": "Implement API",
        "priority": 2,
        "estimated_min": 60,
        "recurrence": "weekly",
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}
    assert tasks == []


def test_create_task_returns_404_when_goal_is_inactive(client, goal_factory):
    inactive_goal = goal_factory(goal_id=1, title="Inactive Goal")
    inactive_goal.active = False

    payload = {
        "goal_id": inactive_goal.id,
        "title": "Implement API",
        "priority": 2,
        "estimated_min": 60,
        "recurrence": "weekly",
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}
    assert tasks == []


@pytest.mark.parametrize("priority", [0, 4])
def test_create_task_rejects_invalid_priority(client, goal_factory, priority):
    goal = goal_factory()
    payload = {
        "goal_id": goal.id,
        "title": "Implement API",
        "priority": priority,
        "estimated_min": 60,
        "recurrence": "weekly",
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 422
    assert tasks == []


def test_create_task_rejects_invalid_estimated_min(client, goal_factory):
    goal = goal_factory()
    payload = {
        "goal_id": goal.id,
        "title": "Implement API",
        "priority": 2,
        "estimated_min": 0,  # Invalid estimated_min
        "recurrence": "weekly",
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 422
    assert tasks == []


def test_create_task_rejects_invalid_recurrence(client, goal_factory):
    goal = goal_factory()
    payload = {
        "goal_id": goal.id,
        "title": "Implement API",
        "priority": 2,
        "estimated_min": 60,
        "recurrence": "yearly",  # Invalid recurrence
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 422
    assert tasks == []


def test_get_tasks_returns_empty_list_when_no_tasks(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_get_tasks_returns_list_of_tasks(client, goal_factory, task_factory):
    goal = goal_factory()
    task1 = task_factory(task_id=1, goal_id=goal.id, title="Task 1")
    task2 = task_factory(task_id=2, goal_id=goal.id, title="Task 2")

    response = client.get("/tasks")
    assert response.status_code == 200

    data = response.json()
    returned_tasks = [Task.model_validate(item) for item in data]
    assert len(returned_tasks) == 2
    assert returned_tasks[0].title == task1.title
    assert returned_tasks[1].title == task2.title


def test_get_tasks_excludes_inactive_tasks(client, goal_factory, task_factory):
    goal = goal_factory()
    active_task = task_factory(task_id=1, goal_id=goal.id, title="Active Task")
    inactive_task = task_factory(task_id=2, goal_id=goal.id, title="Inactive Task")
    inactive_task.is_active = False

    response = client.get("/tasks")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == active_task.id
    assert data[0]["title"] == "Active Task"


def test_get_tasks_excludes_tasks_with_inactive_goals(client, goal_factory, task_factory):
    active_goal = goal_factory(goal_id=1)
    inactive_goal = goal_factory(goal_id=2, title="Archived Goal")
    inactive_goal.active = False
    active_task = task_factory(task_id=1, goal_id=active_goal.id, title="Active Task")
    task_with_inactive_goal = task_factory(
        task_id=2, goal_id=inactive_goal.id, title="Task from Archived Goal"
    )

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [active_task.id]
    assert task_with_inactive_goal.is_active is True


def test_get_task_by_id_returns_404_for_inactive_task(client, goal_factory, task_factory):
    goal = goal_factory()
    inactive_task = task_factory(task_id=1, goal_id=goal.id, title="Inactive Task")
    inactive_task.is_active = False

    response = client.get(f"/tasks/{inactive_task.id}")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_get_task_by_id_returns_404_when_goal_is_inactive(
    client, goal_factory, task_factory
):
    goal = goal_factory()
    goal.active = False
    task = task_factory(goal_id=goal.id)

    response = client.get(f"/tasks/{task.id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}
    assert task.is_active is True


def test_get_task_by_id_returns_404_when_task_does_not_exist(client):
    response = client.get("/tasks/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_get_task_by_id_returns_200_for_existent_task(client, goal_factory, task_factory):
    goal = goal_factory()
    task = task_factory(task_id=1, goal_id=goal.id, title="Active Task")

    response = client.get(f"/tasks/{task.id}")
    assert response.status_code == 200

    data = response.json()
    returned_task = Task.model_validate(data)
    assert returned_task.id == task.id
    assert returned_task.title == task.title
    assert returned_task.goal_id == task.goal_id


def test_get_tasks_for_goal_returns_empty_list_when_no_tasks(client, goal_factory):
    goal = goal_factory()
    response = client.get(f"/goals/{goal.id}/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_get_tasks_for_inactive_goal_returns_404(client, goal_factory):
    inactive_goal = goal_factory(goal_id=1, title="Inactive Goal")
    inactive_goal.active = False

    response = client.get(f"/goals/{inactive_goal.id}/tasks")
    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}


def test_get_tasks_for_goal_returns_404_when_goal_does_not_exist(client):
    response = client.get("/goals/999/tasks")
    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}


def test_get_tasks_for_goal_returns_list_of_tasks(client, goal_factory, task_factory):
    goal = goal_factory()
    task1 = task_factory(task_id=1, goal_id=goal.id, title="Task 1")
    task2 = task_factory(task_id=2, goal_id=goal.id, title="Task 2")

    response = client.get(f"/goals/{goal.id}/tasks")
    assert response.status_code == 200

    data = response.json()
    returned_tasks = [Task.model_validate(item) for item in data]
    assert len(returned_tasks) == 2
    assert returned_tasks[0].title == task1.title
    assert returned_tasks[1].title == task2.title


def test_get_tasks_for_goal_excludes_inactive_tasks(client, goal_factory, task_factory):
    goal = goal_factory()
    active_task = task_factory(task_id=1, goal_id=goal.id, title="Active Task")
    inactive_task = task_factory(task_id=2, goal_id=goal.id, title="Inactive Task")
    inactive_task.is_active = False

    response = client.get(f"/goals/{goal.id}/tasks")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == active_task.id
    assert data[0]["title"] == "Active Task"


@pytest.mark.parametrize(
    ("payload", "updated_fields"),
    [
        ({"goal_id": 2}, {"goal_id": 2}),
        ({"title": "Updated task"}, {"title": "Updated task"}),
        ({"priority": 3}, {"priority": 3}),
        ({"estimated_min": 90}, {"estimated_min": 90}),
        ({"recurrence": "monthly"}, {"recurrence": Recurrence.monthly}),
    ],
)
def test_update_task_updates_only_provided_field(
    client, goal_factory, task_factory, payload, updated_fields
):
    goal_factory(goal_id=1)
    goal_factory(goal_id=2, title="Target Goal")
    task = task_factory()
    expected = task.model_copy(update=updated_fields)

    response = client.patch(f"/tasks/{task.id}", json=payload)

    assert response.status_code == 200
    assert Task.model_validate(response.json()) == expected


def test_update_task_updates_all_fields(client, goal_factory, task_factory):
    current_goal = goal_factory(goal_id=1)
    target_goal = goal_factory(goal_id=2, title="Target Goal")
    task = task_factory(goal_id=current_goal.id)
    other_task = task_factory(task_id=2, goal_id=current_goal.id, title="Other Task")
    payload = {
        "goal_id": target_goal.id,
        "title": "Updated task",
        "priority": 3,
        "estimated_min": 90,
        "recurrence": "monthly",
    }

    response = client.patch(f"/tasks/{task.id}", json=payload)

    assert response.status_code == 200
    updated_task = Task.model_validate(response.json())
    assert updated_task.goal_id == target_goal.id
    assert updated_task.title == "Updated task"
    assert updated_task.priority == 3
    assert updated_task.estimated_min == 90
    assert updated_task.recurrence == Recurrence.monthly
    assert task.goal_id == target_goal.id
    assert other_task.goal_id == current_goal.id
    assert other_task.title == "Other Task"


def test_update_task_with_no_fields_leaves_task_unchanged(
    client, goal_factory, task_factory
):
    goal = goal_factory()
    task = task_factory(goal_id=goal.id)
    original = task.model_copy()

    response = client.patch(f"/tasks/{task.id}", json={})

    assert response.status_code == 200
    assert Task.model_validate(response.json()) == original
    assert task == original


@pytest.mark.parametrize(
    "field", ["goal_id", "title", "priority", "estimated_min", "recurrence"]
)
def test_update_task_rejects_null_fields(client, goal_factory, task_factory, field):
    goal = goal_factory()
    task = task_factory(goal_id=goal.id)
    original = task.model_copy()

    response = client.patch(f"/tasks/{task.id}", json={field: None})

    assert response.status_code == 422
    assert task == original


def test_update_task_returns_404_for_missing_task(client):
    response = client.patch("/tasks/999", json={"title": "Updated task"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


@pytest.mark.parametrize("inactive_part", ["task", "goal"])
def test_update_task_returns_404_for_inaccessible_task(
    client, goal_factory, task_factory, inactive_part
):
    goal = goal_factory()
    task = task_factory(goal_id=goal.id)
    if inactive_part == "task":
        task.is_active = False
    else:
        goal.active = False

    response = client.patch(f"/tasks/{task.id}", json={"title": "Updated task"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}
    assert task.title == "Implement API"


@pytest.mark.parametrize("inactive", [False, True])
def test_update_task_rejects_missing_or_inactive_target_goal_without_changes(
    client, goal_factory, task_factory, inactive
):
    current_goal = goal_factory(goal_id=1)
    task = task_factory(goal_id=current_goal.id)
    target_goal_id = 999
    if inactive:
        target_goal = goal_factory(goal_id=2, title="Inactive Goal")
        target_goal.active = False
        target_goal_id = target_goal.id

    response = client.patch(
        f"/tasks/{task.id}",
        json={"goal_id": target_goal_id, "title": "Should not be applied"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}
    assert task.goal_id == current_goal.id
    assert task.title == "Implement API"


@pytest.mark.parametrize(
    "payload",
    [
        {"title": ""},
        {"title": " \t\n"},
        {"priority": 0},
        {"priority": 4},
        {"estimated_min": 0},
        {"recurrence": "yearly"},
    ],
)
def test_update_task_rejects_invalid_fields_without_changes(
    client, goal_factory, task_factory, payload
):
    goal = goal_factory()
    task = task_factory(goal_id=goal.id)
    original = task.model_copy()

    response = client.patch(f"/tasks/{task.id}", json=payload)

    assert response.status_code == 422
    assert task == original


def test_delete_task_returns_204_for_nonexistent_task(client):
    response = client.delete("/tasks/999")

    assert response.status_code == 204
    assert response.content == b""


def test_delete_task_soft_deletes_task_and_hides_it_from_reads(
    client, goal_factory, task_factory
):
    goal = goal_factory()
    task = task_factory(goal_id=goal.id)

    response = client.delete(f"/tasks/{task.id}")

    assert response.status_code == 204
    assert response.content == b""
    assert task in tasks
    assert task.is_active is False
    assert client.get("/tasks").json() == []
    assert client.get(f"/tasks/{task.id}").status_code == 404


def test_delete_task_is_idempotent(client, goal_factory, task_factory):
    goal = goal_factory()
    task = task_factory(goal_id=goal.id)

    first_response = client.delete(f"/tasks/{task.id}")
    second_response = client.delete(f"/tasks/{task.id}")

    assert first_response.status_code == 204
    assert second_response.status_code == 204
    assert tasks == [task]
    assert task.is_active is False


def test_delete_task_with_archived_parent_goal_returns_204_and_deactivates_task(
    client, goal_factory, task_factory
):
    goal = goal_factory()
    goal.active = False
    task = task_factory(goal_id=goal.id)

    response = client.delete(f"/tasks/{task.id}")

    assert response.status_code == 204
    assert task.is_active is False
