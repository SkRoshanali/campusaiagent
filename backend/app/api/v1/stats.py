from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.core.database import get_db
from app.models.user import User
from app.models.course import Course, UserCourseEnrollment
from app.models.roadmap import Problem, RoadmapTopic
from app.models.progress import UserProgress
from app.schemas.stats import DashboardStatsResponse, DifficultyBreakdown, CourseProgressStats, DailyActivity
from app.api.deps import get_current_user

router = APIRouter()

@router.get("", response_model=DashboardStatsResponse)
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. Fetch total solved and difficulty breakdown
    progress_res = await db.execute(
        select(UserProgress, Problem.difficulty)
        .join(Problem, UserProgress.problem_id == Problem.id)
        .filter(UserProgress.user_id == current_user.id, UserProgress.status == "completed")
    )
    progress_data = progress_res.all()
    
    total_solved = len(progress_data)
    
    diff_breakdown = DifficultyBreakdown()
    for prog, difficulty in progress_data:
        if difficulty == "easy":
            diff_breakdown.easy_solved += 1
        elif difficulty == "medium":
            diff_breakdown.medium_solved += 1
        elif difficulty == "hard":
            diff_breakdown.hard_solved += 1
            
    # Calculate total problems available across enrolled courses for difficulty totals
    enrollment_res = await db.execute(
        select(UserCourseEnrollment, Course)
        .join(Course, UserCourseEnrollment.course_id == Course.id)
        .filter(UserCourseEnrollment.user_id == current_user.id)
    )
    enrollments = enrollment_res.all()
    
    course_stats = []
    enrolled_course_ids = [e.Course.id for e in enrollments]
    
    if enrolled_course_ids:
        # Get total problem counts by difficulty for these courses
        problem_counts_res = await db.execute(
            select(Problem.difficulty, func.count(Problem.id))
            .join(RoadmapTopic, Problem.topic_id == RoadmapTopic.id)
            .filter(RoadmapTopic.course_id.in_(enrolled_course_ids))
            .group_by(Problem.difficulty)
        )
        for diff, count in problem_counts_res.all():
            if diff == "easy":
                diff_breakdown.easy_total = count
            elif diff == "medium":
                diff_breakdown.medium_total = count
            elif diff == "hard":
                diff_breakdown.hard_total = count
                
        # Calculate per-course progress
        for enroll, course in enrollments:
            # We already track progress_percent on enrollment, but we can also count solved
            course_solved = await db.execute(
                select(func.count(UserProgress.id))
                .join(Problem, UserProgress.problem_id == Problem.id)
                .join(RoadmapTopic, Problem.topic_id == RoadmapTopic.id)
                .filter(
                    UserProgress.user_id == current_user.id,
                    UserProgress.status == "completed",
                    RoadmapTopic.course_id == course.id
                )
            )
            solved = course_solved.scalar() or 0
            
            course_total = await db.execute(
                select(func.count(Problem.id))
                .join(RoadmapTopic, Problem.topic_id == RoadmapTopic.id)
                .filter(RoadmapTopic.course_id == course.id)
            )
            total = course_total.scalar() or 0
            
            course_stats.append(
                CourseProgressStats(
                    course_id=course.id,
                    course_name=course.name,
                    course_slug=course.slug,
                    progress_percent=(solved / total * 100.0) if total > 0 else 0.0,
                    solved_problems=solved,
                    total_problems=total
                )
            )
            
    # Heatmap logic (simplified to last 30 days of completion dates)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    heatmap_res = await db.execute(
        select(func.date(UserProgress.completed_at), func.count(UserProgress.id))
        .filter(
            UserProgress.user_id == current_user.id,
            UserProgress.status == "completed",
            UserProgress.completed_at >= thirty_days_ago
        )
        .group_by(func.date(UserProgress.completed_at))
    )
    
    activity_heatmap = []
    for date_str, count in heatmap_res.all():
        if date_str:
            activity_heatmap.append(DailyActivity(date=str(date_str), count=count))
            
    return DashboardStatsResponse(
        streak_count=current_user.streak_count,
        total_solved=total_solved,
        active_course_id=current_user.active_course_id,
        difficulty_breakdown=diff_breakdown,
        course_progress=course_stats,
        activity_heatmap=activity_heatmap
    )
