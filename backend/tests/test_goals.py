from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from backend.main import Goal, app, goals


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_goals():
    goals.clear()
    yield
    goals.clear()


@pytest.fixture
def goal_factory():
    def create_goal(
        goal_id=1,
        title="Learn System Design",
        description="Study core distributed systems concepts",
    ):
        goal = Goal(
            id=goal_id,
            title=title,
            description=description,
            created_at=datetime.now(timezone.utc),
            active=True,
        )
        goals.append(goal)
        return goal

    return create_goal


def test_create_goal_returns_201_with_server_generated_fields(client):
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


def test_create_goal_rejects_missing_title(client):
    response = client.post("/goals", json={"description": "A description"})
    assert response.status_code == 422
    assert goals == []


@pytest.mark.parametrize("title", ["", " \t\n"])
def test_create_goal_rejects_empty_or_whitespace_only_title(client, title):
    response = client.post(
        "/goals", json={"title": title, "description": "A description"}
    )
    assert response.status_code == 422
    assert goals == []


def test_create_goal_accepts_empty_description(client):
    response = client.post("/goals", json={"title": "A valid title", "description": ""})
    assert response.status_code == 201
    assert response.json()["description"] == ""


def test_get_goals_without_goals_returns_empty_list(client):
    response = client.get("/goals")
    assert response.status_code == 200
    assert response.json() == []


def test_get_goals_with_existing_goals_returns_list_of_goals(client, goal_factory):
    goal1 = goal_factory()
    goal2 = goal_factory(
        goal_id=2,
        title="Learn FastAPI",
        description="Build a REST API with FastAPI",
    )

    response = client.get("/goals")
    assert response.status_code == 200

    data = response.json()
    returned_goals = [Goal.model_validate(item) for item in data]
    assert len(returned_goals) == 2
    assert returned_goals[0].title == goal1.title
    assert returned_goals[1].title == goal2.title


def test_get_goals_excludes_archived_goals(client, goal_factory):
    active_goal = goal_factory(goal_id=1, title="Active Goal")
    archived_goal = goal_factory(goal_id=2, title="Archived Goal")
    archived_goal.active = False

    response = client.get("/goals")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == active_goal.id
    assert data[0]["title"] == "Active Goal"


def test_get_goal_by_id_returns_404_for_inactive_goal(client, goal_factory):
    inactive_goal = goal_factory(goal_id=1, title="Inactive Goal")
    inactive_goal.active = False

    response = client.get(f"/goals/{inactive_goal.id}")
    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}

def test_get_goal_by_id_returns_200_for_existent_goal(client, goal_factory):
    goal = goal_factory()

    response = client.get(f"/goals/{goal.id}")
    assert response.status_code == 200

    data = response.json()
    returned_goal = Goal.model_validate(data)
    assert returned_goal.id == goal.id
    assert returned_goal.title == goal.title
    assert returned_goal.description == goal.description


def test_get_goal_by_id_returns_404_for_nonexistent_goal(client):
    response = client.get("/goals/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}


def test_update_goal_title_returns_200(client, goal_factory):
    goal = goal_factory()

    updated_title = "Master System Design"
    payload = {"title": updated_title}

    response = client.patch(f"/goals/{goal.id}", json=payload)
    assert response.status_code == 200

    data = response.json()
    updated_goal = Goal.model_validate(data)
    assert updated_goal.title == updated_title
    assert updated_goal.description == goal.description


def test_update_goal_with_fields_not_provided_does_not_change_them(
    client, goal_factory
):
    goal = goal_factory()

    payload = {}

    response = client.patch(f"/goals/{goal.id}", json=payload)
    assert response.status_code == 200

    data = response.json()
    updated_goal = Goal.model_validate(data)
    assert updated_goal.title == goal.title
    assert updated_goal.description == goal.description


def test_update_goal_description_returns_200(client, goal_factory):
    goal = goal_factory()

    updated_description = "Deep dive into distributed systems"
    payload = {"description": updated_description}

    response = client.patch(f"/goals/{goal.id}", json=payload)
    assert response.status_code == 200

    data = response.json()
    updated_goal = Goal.model_validate(data)
    assert updated_goal.title == goal.title
    assert updated_goal.description == updated_description


def test_update_nonexistent_goal_returns_404(client):
    payload = {"title": "Master System Design"}
    response = client.patch("/goals/999", json=payload)
    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}


def test_update_inactive_goal_returns_404(client, goal_factory):
    inactive_goal = goal_factory(goal_id=1, title="Inactive Goal")
    inactive_goal.active = False

    payload = {"title": "Master System Design"}
    response = client.patch(f"/goals/{inactive_goal.id}", json=payload)
    assert response.status_code == 404
    assert response.json() == {"detail": "Goal not found"}


def test_update_goal_rejects_null_title(client, goal_factory):
    goal = goal_factory()

    response = client.patch(f"/goals/{goal.id}", json={"title": None})
    assert response.status_code == 422
    assert goal.title == "Learn System Design"


@pytest.mark.parametrize("title", ["", " \t\n"])
def test_update_goal_rejects_empty_or_whitespace_only_title(
    client, goal_factory, title
):
    goal = goal_factory()

    response = client.patch(f"/goals/{goal.id}", json={"title": title})
    assert response.status_code == 422
    assert goal.title == "Learn System Design"


def test_delete_goal_returns_204_for_nonexistent_goal(client):
    response = client.delete("/goals/999")
    assert response.status_code == 204


def test_delete_goal_returns_204_for_existent_goal(client, goal_factory):
    goal = goal_factory()

    response = client.delete(f"/goals/{goal.id}")
    assert response.status_code == 204
    assert goals == [goal]
    assert goal.active is False


def test_delete_goal_is_idempotent(client, goal_factory):
    goal = goal_factory()

    first_response = client.delete(f"/goals/{goal.id}")
    second_response = client.delete(f"/goals/{goal.id}")

    assert first_response.status_code == 204
    assert second_response.status_code == 204
    assert goals == [goal]
    assert goal.active is False
