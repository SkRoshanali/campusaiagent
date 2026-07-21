from pydantic import BaseModel
from typing import List

class DifficultyBreakdown(BaseModel):
    easy_solved: int = 0
    easy_total: int = 0
    medium_solved: int = 0
    medium_total: int = 0
    hard_solved: int = 0
    hard_total: int = 0

class CourseProgressStats(BaseModel):
    course_id: int
    course_name: str
    course_slug: str
    progress_percent: float
    solved_problems: int
    total_problems: int

class DailyActivity(BaseModel):
    date: str  # YYYY-MM-DD
    count: int

class DashboardStatsResponse(BaseModel):
    streak_count: int
    total_solved: int
    active_course_id: int | None
    difficulty_breakdown: DifficultyBreakdown
    course_progress: List[CourseProgressStats]
    activity_heatmap: List[DailyActivity]
