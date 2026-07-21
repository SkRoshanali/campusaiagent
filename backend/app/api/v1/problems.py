from datetime import datetime, timedelta, date
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.models.roadmap import Problem
from app.models.progress import UserProgress
from app.models.user import User
from app.schemas.progress import UserProgressUpdate, UserProgressResponse
from app.api.deps import get_current_user
from app.services.nudges import evaluate_nudges_task

router = APIRouter()

async def update_streak_and_activity(user: User, db: AsyncSession):
    today = date.today()
    
    if user.last_active_at:
        last_active_date = user.last_active_at.date()
        if last_active_date == today:
            # Already active today, do nothing to streak
            pass
        elif last_active_date == today - timedelta(days=1):
            # Active yesterday, increment streak
            user.streak_count += 1
        else:
            # Streak broke, reset to 1
            user.streak_count = 1
    else:
        # First activity ever
        user.streak_count = 1
        
    user.last_active_at = datetime.utcnow()
    await db.commit()

@router.patch("/{problem_id}/status", response_model=UserProgressResponse)
async def update_problem_status(
    problem_id: int,
    progress_in: UserProgressUpdate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check if problem exists
    result = await db.execute(select(Problem).filter(Problem.id == problem_id))
    problem = result.scalars().first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
        
    # Get or create progress
    progress_result = await db.execute(
        select(UserProgress).filter(
            UserProgress.user_id == current_user.id,
            UserProgress.problem_id == problem_id
        )
    )
    progress = progress_result.scalars().first()
    
    old_status = "not_started"
    if not progress:
        progress = UserProgress(
            user_id=current_user.id,
            problem_id=problem_id,
            status=progress_in.status,
            notes=progress_in.notes
        )
        db.add(progress)
    else:
        old_status = progress.status
        progress.status = progress_in.status
        if progress_in.notes is not None:
            progress.notes = progress_in.notes
            
    # Set status-specific timestamps
    now = datetime.utcnow()
    if progress_in.status == "in_progress" and old_status != "in_progress":
        if not progress.started_at:
            progress.started_at = now
    elif progress_in.status == "completed" and old_status != "completed":
        if not progress.started_at:
            progress.started_at = now
        progress.completed_at = now
        
        # User completed a problem! Update streak and last active time
        await update_streak_and_activity(current_user, db)
        
        # Queue nudge evaluation as a background task
        background_tasks.add_task(
            evaluate_nudges_task,
            user_id=current_user.id,
            course_id=current_user.active_course_id,
            completed_problem_id=problem_id
        )
        
    await db.commit()
    await db.refresh(progress)
    return progress
