from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Literal

class NudgeResponse(BaseModel):
    id: int
    user_id: int
    type: str  # completed_n_problems, inactivity, topic_completed
    trigger_context: dict
    shown_at: datetime | None
    cooldown_until: datetime | None

    model_config = ConfigDict(from_attributes=True)

class NudgeRespondRequest(BaseModel):
    response: Literal["continue", "switch", "dismiss"]
    target_course_id: int | None = None
