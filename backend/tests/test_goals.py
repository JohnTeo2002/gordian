from datetime import datetime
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
    print(response.json())

    assert response.status_code == 201

    data = response.json()
    created_goal = Goal.model_validate(data)
    assert created_goal.title == payload["title"]
    assert created_goal.description == payload["description"]
    assert type(created_goal.id) is int and created_goal.id > 0
    assert isinstance(created_goal.created_at, datetime)
    assert created_goal.active is True
    assert len(goals) == 1

