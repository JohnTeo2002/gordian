from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from backend.main import Goal, app, goals

client = TestClient(app)


def test_create_goal_returns_201_with_server_generated_fields():
    goals.clear()
    payload = {
        "title": "Learn System Design",
        "description": "Study core distributed systems concepts",
    }

    response = client.post("/goals", json=payload)

    assert response.status_code == 201

    data = response.json()
    created_goal = Goal.model_validate(data)
    assert created_goal.title == payload["title"]
    assert created_goal.description == payload["description"]
    assert type(created_goal.id) is int and created_goal.id > 0
    assert isinstance(created_goal.created_at, datetime)
    assert created_goal.active is True
    assert len(goals) == 1


def test_create_goal_rejects_missing_title():
    goals.clear()
    response = client.post("/goals", json={"description": "A description"})
    assert response.status_code == 422
    assert goals == []


@pytest.mark.parametrize("title", ["", " \t\n"])
def test_create_goal_rejects_empty_or_whitespace_only_title(title):
    goals.clear()
    response = client.post(
        "/goals", json={"title": title, "description": "A description"}
    )
    assert response.status_code == 422
    assert goals == []


def test_create_goal_accepts_empty_description():
    goals.clear()
    response = client.post("/goals", json={"title": "A valid title", "description": ""})
    assert response.status_code == 201
    assert response.json()["description"] == ""


def test_get_goals_without_goals_returns_empty_list():
    goals.clear()
    response = client.get("/goals")
    assert response.status_code == 200
    assert response.json() == []


def test_get_goals_with_existing_goals_returns_list_of_goals():
    goals.clear()
    goal1 = Goal(
        id=1,
        title="Learn System Design",
        description="Study core distributed systems concepts",
        created_at=datetime.now(timezone.utc),
        active=True,
    )
    goal2 = Goal(
        id=2,
        title="Learn FastAPI",
        description="Build a REST API with FastAPI",
        created_at=datetime.now(timezone.utc),
        active=True,
    )
    goals.extend([goal1, goal2])

    response = client.get("/goals")
    assert response.status_code == 200

    data = response.json()
    returned_goals = [Goal.model_validate(item) for item in data]
    assert len(returned_goals) == 2
    assert returned_goals[0].title == goal1.title
    assert returned_goals[1].title == goal2.title


def test_get_goal_by_id_returns_200_for_existent_goal():
    goals.clear()
    goal = Goal(
        id=1,
        title="Learn System Design",
        description="Study core distributed systems concepts",
        created_at=datetime.now(timezone.utc),
        active=True,
    )
    goals.append(goal)

    response = client.get(f"/goals/{goal.id}")
    assert response.status_code == 200

    data = response.json()
    returned_goal = Goal.model_validate(data)
    assert returned_goal.id == goal.id
    assert returned_goal.title == goal.title
    assert returned_goal.description == goal.description


def test_get_goal_by_id_returns_404_for_nonexistent_goal():
    goals.clear()
    response = client.get("/goals/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}


def test_update_goal_title_returns_200():
    goals.clear()
    goal = Goal(
        id=1,
        title="Learn System Design",
        description="Study core distributed systems concepts",
        created_at=datetime.now(timezone.utc),
        active=True,
    )
    goals.append(goal)

    updated_title = "Master System Design"
    payload = {"title": updated_title}

    response = client.patch(f"/goals/{goal.id}", json=payload)
    assert response.status_code == 200

    data = response.json()
    updated_goal = Goal.model_validate(data)
    assert updated_goal.title == updated_title
    assert updated_goal.description == goal.description


def test_update_goal_description_returns_200():
    goals.clear()
    goal = Goal(
        id=1,
        title="Learn System Design",
        description="Study core distributed systems concepts",
        created_at=datetime.now(timezone.utc),
        active=True,
    )
    goals.append(goal)

    updated_description = "Deep dive into distributed systems"
    payload = {"description": updated_description}

    response = client.patch(f"/goals/{goal.id}", json=payload)
    assert response.status_code == 200

    data = response.json()
    updated_goal = Goal.model_validate(data)
    assert updated_goal.title == goal.title
    assert updated_goal.description == updated_description


def test_update_nonexistent_goal_returns_404():
    goals.clear()
    payload = {"title": "Master System Design"}
    response = client.patch("/goals/999", json=payload)
    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}


def test_update_goal_rejects_null_title():
    goals.clear()
    goal = Goal(
        id=1,
        title="Learn System Design",
        description="Study core distributed systems concepts",
        created_at=datetime.now(timezone.utc),
        active=True,
    )
    goals.append(goal)

    response = client.patch(f"/goals/{goal.id}", json={"title": None})
    assert response.status_code == 422
    assert goal.title == "Learn System Design"


@pytest.mark.parametrize("title", ["", " \t\n"])
def test_update_goal_rejects_empty_or_whitespace_only_title(title):
    goals.clear()
    goal = Goal(
        id=1,
        title="Learn System Design",
        description="Study core distributed systems concepts",
        created_at=datetime.now(timezone.utc),
        active=True,
    )
    goals.append(goal)

    response = client.patch(f"/goals/{goal.id}", json={"title": title})
    assert response.status_code == 422
    assert goal.title == "Learn System Design"
