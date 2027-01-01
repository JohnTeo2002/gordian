import uuid
from collections.abc import Generator
from datetime import datetime
from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import Engine, create_engine, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from backend.database.models import GoalDB
from backend.database.session import get_db_session
from backend.main import Goal, app


class _TestDatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    test_database_url: str | None = None


@pytest.fixture(scope="session")
def test_engine() -> Generator[Engine, None, None]:
    """Create a verified SQLAlchemy Engine targeting gordian_test for the test session."""
    database_url = _TestDatabaseSettings().test_database_url
    if not database_url:
        pytest.fail(
            "TEST_DATABASE_URL is not set. Export it or add it to .env, e.g. "
            "'postgresql+psycopg://gordian:<password>@127.0.0.1:5432/gordian_test'."
        )

    parsed_url = make_url(database_url)
    if parsed_url.database != "gordian_test":
        pytest.fail(
            f"Refusing to run against URL targeting database {parsed_url.database!r}; "
            "expected 'gordian_test'."
        )

    engine = create_engine(database_url)
    try:
        with engine.connect() as connection:
            current_db = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()
            if current_db != "gordian_test":
                pytest.fail(
                    f"Refusing to run against connected database {current_db!r}; "
                    "expected 'gordian_test'."
                )
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def db_session(test_engine: Engine) -> Generator[Session, None, None]:
    """Provide a SAVEPOINT-backed Session inside an outer transaction that always rolls back."""
    with test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            session = Session(
                bind=connection,
                join_transaction_mode="create_savepoint",
            )
            try:
                yield session
            finally:
                session.close()
        finally:
            transaction.rollback()


def test_goal_flush_generates_id_and_rolls_back(
    test_engine: Engine, db_session: Session
):
    goal = GoalDB(
        title="Learn SQLAlchemy",
        description="Test flush ID generation inside a rolled-back transaction",
    )
    db_session.add(goal)
    db_session.flush()

    assert type(goal.id) is int and goal.id > 0

    with test_engine.connect() as verification_connection:
        persisted_id = verification_connection.execute(
            select(GoalDB.id).where(GoalDB.id == goal.id)
        ).scalar_one_or_none()
        assert persisted_id is None


def test_goal_savepoint_commit_rolls_back_with_outer_transaction(
    test_engine: Engine, db_session: Session
):
    unique_title = f"Savepoint Goal {uuid.uuid4()}"
    goal = GoalDB(
        title=unique_title,
        description="Test savepoint commit isolation inside outer transaction",
    )
    db_session.add(goal)
    db_session.commit()

    assert type(goal.id) is int and goal.id > 0

    visible_id = db_session.connection().execute(
        select(GoalDB.id).where(
            GoalDB.id == goal.id,
            GoalDB.title == unique_title,
        )
    ).scalar_one_or_none()
    assert visible_id == goal.id

    with test_engine.connect() as verification_connection:
        persisted_id = verification_connection.execute(
            select(GoalDB.id).where(GoalDB.id == goal.id)
        ).scalar_one_or_none()
        assert persisted_id is None


def test_fastapi_dependency_override_receives_substituted_session(
    db_session: Session,
):
    test_app = FastAPI()
    received_sessions: list[Session] = []

    @test_app.get("/_test-db-session")
    def probe_db_session(
        session: Annotated[Session, Depends(get_db_session)],
    ):
        received_sessions.append(session)
        return {"ok": True}

    def override_get_db_session() -> Generator[Session, None, None]:
        yield db_session

    test_app.dependency_overrides[get_db_session] = override_get_db_session
    try:
        client = TestClient(test_app)
        response = client.get("/_test-db-session")
        assert response.status_code == 200
        assert response.json() == {"ok": True}
        assert received_sessions == [db_session]
    finally:
        test_app.dependency_overrides.clear()


def test_create_goal_persists_to_database(db_session: Session):
    def override_get_db_session() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session
    try:
        client = TestClient(app)
        payload = {
            "title": "Learn PostgreSQL",
            "description": "Understand database persistence",
        }

        response = client.post("/goals", json=payload)
        assert response.status_code == 201

        created_goal = Goal.model_validate(response.json())
        assert created_goal.title == payload["title"]
        assert created_goal.description == payload["description"]
        assert type(created_goal.id) is int and created_goal.id > 0
        assert isinstance(created_goal.created_at, datetime)
        assert created_goal.active is True

        persisted_goal = db_session.execute(
            select(GoalDB).where(
                GoalDB.id == created_goal.id,
                GoalDB.title == payload["title"],
                GoalDB.description == payload["description"],
            )
        ).scalar_one_or_none()
        assert persisted_goal is not None
        assert persisted_goal.id == created_goal.id
        assert persisted_goal.title == created_goal.title
        assert persisted_goal.description == created_goal.description
        assert persisted_goal.created_at == created_goal.created_at
        assert persisted_goal.active is True
    finally:
        app.dependency_overrides.pop(get_db_session, None)
