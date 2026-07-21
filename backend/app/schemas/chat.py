from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import List

class MessageCreate(BaseModel):
    content: str

class MessageResponse(BaseModel):
    id: int
    role: str  # user, assistant, function
    content: str | None
    function_call: dict | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class SessionResponse(BaseModel):
    id: int
    started_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ChatSessionDetailResponse(BaseModel):
    id: int
    started_at: datetime
    messages: List[MessageResponse]

    model_config = ConfigDict(from_attributes=True)
