from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

class UserProgressUpdate(BaseModel):
    status: Literal["not_started", "in_progress", "completed"]
    notes: str | None = None

class UserProgressResponse(BaseModel):
    id: int
    user_id: int
    problem_id: int
    status: str
    notes: str | None
    started_at: datetime | None
    completed_at: datetime | None
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
