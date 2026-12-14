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


pytest.fixture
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