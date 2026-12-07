from datetime import date, datetime, timezone
from enum import Enum

from fastapi import FastAPI, status
from pydantic import BaseModel, Field, model_validator

app = FastAPI()

goals = []

@app.get("/health")
async def health_check():
    return {"status": "healthy"}


class Recurrence(Enum):
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    custom = "custom"


class OccurrenceStatus(Enum):
    pending = "pending"
    completed = "completed"


class GoalCreate(BaseModel):
    title: str
    description: str


class Goal(BaseModel):
    id: int
    title: str
    description: str
    created_at: datetime
    active: bool


class Task(BaseModel):
    id: int
    goal_id: int
    title: str
    priority: int = Field(ge=1, le=3)
    estimated_min: int = Field(gt=0)
    recurrence: Recurrence
    created_at: datetime
    is_active: bool


class ScheduledOccurrence(BaseModel):
    id: int
    task_id: int
    occurrence_key: str
    scheduled_date: datetime
    estimated_min: int = Field(gt=0)
    status: OccurrenceStatus
    completed_at: datetime | None = None
    rolled_forward_from: datetime | None = None

    @model_validator(mode="after")
    def completed_at_matches_status(self):
        if self.status == OccurrenceStatus.pending and self.completed_at is not None:
            raise ValueError("completed_at must be null when status is pending")
        if self.status == OccurrenceStatus.completed and self.completed_at is None:
            raise ValueError("completed_at must be set when status is completed")
        return self


class AcceptanceCriteria(BaseModel):
    id: int
    task_id: int
    description: str = Field(min_length=1)
    created_at: datetime


class AC_Per_Occ(BaseModel):
    occ_id: int
    ac_id: int
    completed: bool


@app.post("/goals", response_model=Goal, status_code=status.HTTP_201_CREATED)
def create_goal(goal_in: GoalCreate):
    goal = Goal(
        id=(goals[-1].id + 1) if goals else 1,
        title=goal_in.title,
        description=goal_in.description,
        created_at=datetime.now(timezone.utc),
        active=True,
    )
    goals.append(goal)
    return goal


@app.get("/goals")
def get_goal():
    return goals

