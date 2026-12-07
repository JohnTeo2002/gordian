from datetime import datetime, timezone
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