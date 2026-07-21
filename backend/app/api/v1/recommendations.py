from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.models.course import Course
from app.models.roadmap import Problem
from app.models.user import User
from app.schemas.recommendation import RecommendationResponse
from app.api.deps import get_current_user
from app.services.recommender import get_next_recommendation

router = APIRouter()

@router.get("/next", response_model=RecommendationResponse)
async def get_next_problem(
    course_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    target_course = course_id or current_user.active_course_id
    if not target_course:
        raise HTTPException(status_code=400, detail="No active course selected.")
        
    # Verify course exists
    course_res = await db.execute(select(Course).filter(Course.id == target_course))
    if not course_res.scalars().first():
        raise HTTPException(status_code=404, detail="Course not found.")
        
    rec = await get_next_recommendation(current_user.id, target_course, db)
    if not rec:
        raise HTTPException(status_code=404, detail="No further recommendations available for this course. You may have completed everything!")
        
    # Map the problem model into ProblemResponse shape needed by the schema
    problem = rec["problem"]
    
    return {
        "problem_id": problem.id,
        "course_id": rec["course_id"],
        "reason": rec["reason"],
        "problem": {
            "id": problem.id,
            "topic_id": problem.topic_id,
            "title": problem.title,
            "difficulty": problem.difficulty,
            "external_url": problem.external_url,
            "tags": problem.tags,
            "order_index": problem.order_index,
            "estimated_minutes": problem.estimated_minutes
        }
    }
