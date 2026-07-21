from datetime import datetime
from pydantic import BaseModel, ConfigDict

class CourseResponse(BaseModel):
    id: int
    slug: str
    name: str
    description: str
    icon_url: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UserCourseEnrollmentResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    enrolled_at: datetime
    progress_percent: float
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
