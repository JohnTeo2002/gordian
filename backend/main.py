from datetime import datetime, timezone
from enum import Enum
from typing import Annotated

from fastapi import FastAPI, HTTPException, status
from pydantic import (
    BaseModel,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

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


GoalTitle = Annotated[str, StringConstraints(min_length=1, pattern=r"[\s\S]*\S[\s\S]*")]


class GoalCreate(BaseModel):
    title: GoalTitle
    description: str


class GoalUpdate(BaseModel):
    title: GoalTitle | None = None
    description: str | None = None

    @field_validator("title", mode="before")
    @classmethod
    def reject_null_title(cls, value: object) -> object:
        if value is None:
            raise ValueError("title cannot be null")
        return value


class Goal(BaseModel):
    id: int
    title: GoalTitle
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


@app.get("/goals", response_model=list[Goal])
def get_goals():
    return goals


@app.get("/goals/{goal_id}", response_model=Goal)
def get_goal(goal_id: int):
    for goal in goals:
        if goal.id == goal_id:
            return goal
    raise HTTPException(status_code=404, detail="Goal not found")


@app.patch("/goals/{goal_id}", response_model=Goal)
def update_goal(goal_id: int, goal_in: GoalUpdate):
    for goal in goals:
        if goal.id == goal_id:
            if goal_in.title is not None:
                goal.title = goal_in.title
            if goal_in.description is not None:
                goal.description = goal_in.description
            return goal
    raise HTTPException(status_code=404, detail="Goal not found")
