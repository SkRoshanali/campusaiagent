from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List

from app.core.database import get_db
from app.models.course import Course, UserCourseEnrollment
from app.models.roadmap import RoadmapTopic, Problem
from app.models.progress import UserProgress
from app.schemas.course import CourseResponse, UserCourseEnrollmentResponse
from app.schemas.roadmap import CourseRoadmapResponse, RoadmapTopicWithProblemsResponse, ProblemWithProgressResponse
from app.api.deps import get_current_user

router = APIRouter()

@router.get("", response_model=List[CourseResponse])
async def list_courses(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Course).filter(Course.is_active == True))
    return result.scalars().all()

@router.post("/{course_id}/enroll", response_model=UserCourseEnrollmentResponse)
async def enroll_course(
    course_id: int,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Course).filter(Course.id == course_id))
    course = result.scalars().first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    result = await db.execute(
        select(UserCourseEnrollment).filter(
            UserCourseEnrollment.user_id == current_user.id,
            UserCourseEnrollment.course_id == course_id
        )
    )
    enrollment = result.scalars().first()
    if not enrollment:
        enrollment = UserCourseEnrollment(
            user_id=current_user.id,
            course_id=course_id,
            is_active=True
        )
        db.add(enrollment)
        
    current_user.active_course_id = course_id
    await db.commit()
    await db.refresh(enrollment)
    await db.refresh(current_user)
    return enrollment

@router.get("/{course_id}/roadmap", response_model=CourseRoadmapResponse)
async def get_roadmap(
    course_id: int,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Fetch course
    course_result = await db.execute(select(Course).filter(Course.id == course_id))
    course = course_result.scalars().first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    # Fetch topics for course
    topics_result = await db.execute(
        select(RoadmapTopic)
        .filter(RoadmapTopic.course_id == course_id)
        .order_by(RoadmapTopic.order_index)
    )
    topics = topics_result.scalars().all()
    topic_ids = [t.id for t in topics]
    
    # Fetch all problems for these topics
    problems = []
    if topic_ids:
        problems_result = await db.execute(
            select(Problem)
            .filter(Problem.topic_id.in_(topic_ids))
            .order_by(Problem.order_index)
        )
        problems = problems_result.scalars().all()
        
    problem_ids = [p.id for p in problems]
    
    # Fetch user progress for these problems
    progress_map = {}
    if problem_ids:
        progress_result = await db.execute(
            select(UserProgress)
            .filter(
                UserProgress.user_id == current_user.id,
                UserProgress.problem_id.in_(problem_ids)
            )
        )
        progress_list = progress_result.scalars().all()
        progress_map = {p.problem_id: p for p in progress_list}
        
    # Build topics list with problems and progress status
    topics_response = []
    total_problems_count = len(problems)
    total_completed_count = 0
    
    # Group problems by topic
    problems_by_topic = {}
    for problem in problems:
        problems_by_topic.setdefault(problem.topic_id, []).append(problem)
        
    for topic in topics:
        topic_problems = problems_by_topic.get(topic.id, [])
        problems_response = []
        topic_completed = 0
        
        for problem in topic_problems:
            prog = progress_map.get(problem.id)
            status_val = prog.status if prog else "not_started"
            notes_val = prog.notes if prog else None
            
            if status_val == "completed":
                topic_completed += 1
                total_completed_count += 1
                
            problems_response.append(
                ProblemWithProgressResponse(
                    id=problem.id,
                    topic_id=problem.topic_id,
                    title=problem.title,
                    difficulty=problem.difficulty,
                    external_url=problem.external_url,
                    tags=problem.tags,
                    order_index=problem.order_index,
                    estimated_minutes=problem.estimated_minutes,
                    status=status_val,
                    notes=notes_val
                )
            )
            
        topic_total = len(topic_problems)
        completion_ratio = f"{topic_completed}/{topic_total}" if topic_total > 0 else "0/0"
        progress_percent = (topic_completed / topic_total * 100.0) if topic_total > 0 else 0.0
        
        topics_response.append(
            RoadmapTopicWithProblemsResponse(
                id=topic.id,
                course_id=topic.course_id,
                name=topic.name,
                slug=topic.slug,
                order_index=topic.order_index,
                parent_topic_id=topic.parent_topic_id,
                problems=problems_response,
                completion_ratio=completion_ratio,
                progress_percent=progress_percent
            )
        )
        
    # Calculate overall course completion percent
    total_progress_percent = (total_completed_count / total_problems_count * 100.0) if total_problems_count > 0 else 0.0
    
    # Save enrollment progress percent in the background (lightweight async updates)
    enrollment_result = await db.execute(
        select(UserCourseEnrollment).filter(
            UserCourseEnrollment.user_id == current_user.id,
            UserCourseEnrollment.course_id == course_id
        )
    )
    enrollment = enrollment_result.scalars().first()
    if enrollment and enrollment.progress_percent != total_progress_percent:
        enrollment.progress_percent = total_progress_percent
        await db.commit()
        
    return CourseRoadmapResponse(
        course_id=course.id,
        course_name=course.name,
        course_slug=course.slug,
        topics=topics_response,
        total_progress_percent=total_progress_percent
    )
