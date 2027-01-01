from collections.abc import Generator

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker


class _DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str | None = None


SessionLocal = sessionmaker(autoflush=False)
_engine: Engine | None = None


def _get_engine() -> Engine:
    global _engine
    if _engine is None:
        database_url = _DatabaseSettings().database_url
        if not database_url:
            raise RuntimeError("DATABASE_URL is not set.")
        _engine = create_engine(database_url)
    return _engine


def get_db_session() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy Session and close it after the request."""
    session = SessionLocal(bind=_get_engine())
    try:
        yield session
    finally:
        session.close()
