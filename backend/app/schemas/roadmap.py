from pydantic import BaseModel, ConfigDict
from typing import List, Any

class ProblemResponse(BaseModel):
    id: int
    topic_id: int
    title: str
    difficulty: str
    external_url: str
    tags: List[str] | Any
    order_index: int
    estimated_minutes: int

    model_config = ConfigDict(from_attributes=True)

class ProblemWithProgressResponse(BaseModel):
    id: int
    topic_id: int
    title: str
    difficulty: str
    external_url: str
    tags: List[str] | Any
    order_index: int
    estimated_minutes: int
    status: str  # not_started, in_progress, completed
    notes: str | None

    model_config = ConfigDict(from_attributes=True)

class RoadmapTopicResponse(BaseModel):
    id: int
    course_id: int
    name: str
    slug: str
    order_index: int
    parent_topic_id: int | None

    model_config = ConfigDict(from_attributes=True)

class RoadmapTopicWithProblemsResponse(BaseModel):
    id: int
    course_id: int
    name: str
    slug: str
    order_index: int
    parent_topic_id: int | None
    problems: List[ProblemWithProgressResponse]
    completion_ratio: str  # e.g., "7/12"
    progress_percent: float

    model_config = ConfigDict(from_attributes=True)

class CourseRoadmapResponse(BaseModel):
    course_id: int
    course_name: str
    course_slug: str
    topics: List[RoadmapTopicWithProblemsResponse]
    total_progress_percent: float

    model_config = ConfigDict(from_attributes=True)
