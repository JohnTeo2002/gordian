from datetime import datetime, timezone
from enum import Enum
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import (
    BaseModel,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)
from sqlalchemy.orm import Session

from backend.database.models import GoalDB
from backend.database.session import get_db_session

app = FastAPI()

goals = []
tasks = []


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
TaskTitle = Annotated[str, StringConstraints(min_length=1, pattern=r"[\s\S]*\S[\s\S]*")]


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


class TaskCreate(BaseModel):
    goal_id: int
    title: TaskTitle
    priority: int = Field(ge=1, le=3)
    estimated_min: int = Field(gt=0)
    recurrence: Recurrence


class TaskUpdate(BaseModel):
    goal_id: int = None
    title: TaskTitle = None
    priority: int = Field(default=None, ge=1, le=3)
    estimated_min: int = Field(default=None, gt=0)
    recurrence: Recurrence = None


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
def create_goal(
    goal_in: GoalCreate,
    db: Annotated[Session, Depends(get_db_session)],
):
    goal = GoalDB(
        title=goal_in.title,
        description=goal_in.description,
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return Goal.model_validate(goal, from_attributes=True)


@app.get("/goals", response_model=list[Goal])
def get_goals():
    return [goal for goal in goals if goal.active]


def _find_goal(goal_id: int, *, active_only: bool = True) -> Goal | None:
    """Return the matching goal from storage, optionally filtering to active goals."""
    for goal in goals:
        if active_only and not goal.active:
            continue
        if goal.id == goal_id:
            return goal
    return None


def _get_active_goal_or_404(goal_id: int) -> Goal:
    """Return an active goal by ID or raise 404 if missing or archived."""
    goal = _find_goal(goal_id, active_only=True)
    if goal is None:
        raise HTTPException(status_code=404, detail="Goal not found")
    return goal


@app.get("/goals/{goal_id}", response_model=Goal)
def get_goal(goal_id: int):
    return _get_active_goal_or_404(goal_id)


@app.patch("/goals/{goal_id}", response_model=Goal)
def update_goal(goal_id: int, goal_in: GoalUpdate):
    goal = _get_active_goal_or_404(goal_id)
    if goal_in.title is not None:
        goal.title = goal_in.title
    if goal_in.description is not None:
        goal.description = goal_in.description
    return goal


@app.delete("/goals/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(goal_id: int):
    goal = _find_goal(goal_id, active_only=False)
    if goal is not None:
        goal.active = False


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task_in: TaskCreate):
    # Ensure the goal exists and is active before creating the task
    _get_active_goal_or_404(task_in.goal_id)

    task = Task(
        id=(tasks[-1].id + 1) if tasks else 1,
        goal_id=task_in.goal_id,
        title=task_in.title,
        priority=task_in.priority,
        estimated_min=task_in.estimated_min,
        recurrence=task_in.recurrence,
        created_at=datetime.now(timezone.utc),
        is_active=True,
    )
    tasks.append(task)
    return task


def _is_task_accessible(task: Task) -> bool:
    return task.is_active and _find_goal(task.goal_id, active_only=True) is not None


def _find_task(task_id: int) -> Task | None:
    for task in tasks:
        if task.id == task_id:
            return task
    return None


def _get_accessible_task_or_404(task_id: int) -> Task:
    task = _find_task(task_id)
    if task is None or not _is_task_accessible(task):
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.get("/tasks", response_model=list[Task])
def get_tasks():
    return [task for task in tasks if _is_task_accessible(task)]


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    return _get_accessible_task_or_404(task_id)


@app.get("/goals/{goal_id}/tasks", response_model=list[Task])
def get_tasks_for_goal(goal_id: int):
    _get_active_goal_or_404(goal_id)
    return [task for task in tasks if task.goal_id == goal_id and task.is_active]


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_in: TaskUpdate):
    task = _get_accessible_task_or_404(task_id)
    if "goal_id" in task_in.model_fields_set:
        _get_active_goal_or_404(task_in.goal_id)
        task.goal_id = task_in.goal_id
    if "title" in task_in.model_fields_set:
        task.title = task_in.title
    if "priority" in task_in.model_fields_set:
        task.priority = task_in.priority
    if "estimated_min" in task_in.model_fields_set:
        task.estimated_min = task_in.estimated_min
    if "recurrence" in task_in.model_fields_set:
        task.recurrence = task_in.recurrence
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    task = _find_task(task_id)
    if task is not None:
        task.is_active = False


