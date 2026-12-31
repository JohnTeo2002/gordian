from datetime import datetime

from sqlalchemy import Boolean, DateTime, Identity, Integer, Text, func, true
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class GoalDB(Base):
    __tablename__ = "goals"

    id: Mapped[int] = mapped_column(
        Integer, Identity(always=True), primary_key=True
    )
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.current_timestamp(),
    )
    active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=true()
    )