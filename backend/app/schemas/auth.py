from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class TokenPayload(BaseModel):
    sub: str
    exp: int
    type: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    streak_count: int
    active_course_id: int | None
    last_active_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UpdateUserActiveCourse(BaseModel):
    active_course_id: int | None
