from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.schemas.roadmap import ProblemResponse

class RecommendationResponse(BaseModel):
    problem_id: int
    course_id: int
    reason: str
    problem: ProblemResponse

    model_config = ConfigDict(from_attributes=True)

class RecommendationLogResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    problem_id: int
    reason: str
    created_at: datetime
    was_followed: bool

    model_config = ConfigDict(from_attributes=True)
