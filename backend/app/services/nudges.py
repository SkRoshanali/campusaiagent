from datetime import datetime, timedelta
from sqlalchemy.future import select
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import async_session_maker
from app.models.user import User
from app.models.course import Course
from app.models.roadmap import RoadmapTopic, Problem
from app.models.progress import UserProgress
from app.models.nudge import Nudge

async def evaluate_nudges_task(user_id: int, course_id: int | None, completed_problem_id: int):
    if not course_id:
        return
        
    async with async_session_maker() as db:
        # 1. Fetch Course details
        course_result = await db.execute(select(Course).filter(Course.id == course_id))
        course = course_result.scalars().first()
        if not course:
            return
            
        # Count total completed problems for this user in this course
        # Find all topic IDs in this course
        topic_ids_result = await db.execute(select(RoadmapTopic.id).filter(RoadmapTopic.course_id == course_id))
        topic_ids = topic_ids_result.scalars().all()
        if not topic_ids:
            return
            
        # Get count of completed problems in the course
        completed_result = await db.execute(
            select(func.count(UserProgress.id))
            .join(Problem, UserProgress.problem_id == Problem.id)
            .filter(
                UserProgress.user_id == user_id,
                UserProgress.status == "completed",
                Problem.topic_id.in_(topic_ids)
            )
        )
        completed_count = completed_result.scalar() or 0
        
        # Check Interval Nudge (every N problems completed, configurable per course)
        from app.core.config import settings
        interval = settings.NUDGE_PROBLEM_INTERVAL
        if completed_count > 0 and completed_count % interval == 0:
            # Check if this nudge was already created recently to avoid duplication
            recent_nudge_result = await db.execute(
                select(Nudge).filter(
                    Nudge.user_id == user_id,
                    Nudge.type == "completed_n_problems"
                )
            )
            recent_nudges = recent_nudge_result.scalars().all()
            
            # Simple check to see if we've already done this specific completion count
            already_fired = False
            for rn in recent_nudges:
                if rn.trigger_context.get("count") == completed_count:
                    already_fired = True
                    break
                    
            if not already_fired:
                nudge = Nudge(
                    user_id=user_id,
                    type="completed_n_problems",
                    trigger_context={
                        "count": completed_count,
                        "course_id": course_id,
                        "course_name": course.name
                    },
                    cooldown_until=datetime.utcnow() + timedelta(days=1)
                )
                db.add(nudge)
                await db.commit()
                return # Return so we don't trigger two nudges in one go
                
        # Check Topic Completion
        # Find the topic of the completed problem
        completed_prob_result = await db.execute(select(Problem).filter(Problem.id == completed_problem_id))
        completed_prob = completed_prob_result.scalars().first()
        if not completed_prob:
            return
            
        topic_id = completed_prob.topic_id
        # Get all problem IDs in this topic
        topic_probs_result = await db.execute(select(Problem.id).filter(Problem.topic_id == topic_id))
        topic_prob_ids = topic_probs_result.scalars().all()
        
        # Get completed count in this topic
        topic_completed_result = await db.execute(
            select(func.count(UserProgress.id))
            .filter(
                UserProgress.user_id == user_id,
                UserProgress.problem_id.in_(topic_prob_ids),
                UserProgress.status == "completed"
            )
        )
        topic_completed_count = topic_completed_result.scalar() or 0
        
        if topic_completed_count == len(topic_prob_ids) and len(topic_prob_ids) > 0:
            # Topic is 100% complete!
            # Check if we already triggered this nudge
            recent_nudge_result = await db.execute(
                select(Nudge).filter(
                    Nudge.user_id == user_id,
                    Nudge.type == "topic_completed"
                )
            )
            recent_nudges = recent_nudge_result.scalars().all()
            
            already_fired = False
            for rn in recent_nudges:
                if rn.trigger_context.get("topic_id") == topic_id:
                    already_fired = True
                    break
                    
            if not already_fired:
                # Fetch topic details
                topic_result = await db.execute(select(RoadmapTopic).filter(RoadmapTopic.id == topic_id))
                topic = topic_result.scalars().first()
                
                # Fetch next topic in the course (by order_index)
                next_topic_result = await db.execute(
                    select(RoadmapTopic)
                    .filter(
                        RoadmapTopic.course_id == course_id,
                        RoadmapTopic.order_index > topic.order_index
                    )
                    .order_by(RoadmapTopic.order_index)
                    .limit(1)
                )
                next_topic = next_topic_result.scalars().first()
                
                trigger_ctx = {
                    "topic_id": topic_id,
                    "topic_name": topic.name,
                    "next_topic_id": next_topic.id if next_topic else None,
                    "next_topic_name": next_topic.name if next_topic else None
                }
                
                nudge = Nudge(
                    user_id=user_id,
                    type="topic_completed",
                    trigger_context=trigger_ctx,
                    cooldown_until=datetime.utcnow() + timedelta(days=1)
                )
                db.add(nudge)
                await db.commit()


async def check_inactivity_nudges_task():
    """Background job to check for inactive users and create nudges."""
    from app.core.config import settings
    from app.core.database import async_session_maker
    
    inactivity_limit = settings.INACTIVITY_DAYS_LIMIT
    threshold_date = datetime.utcnow() - timedelta(days=inactivity_limit)
    
    async with async_session_maker() as db:
        # Find users who haven't been active in N days
        inactive_users_result = await db.execute(
            select(User).filter(
                (User.last_active_at < threshold_date) | (User.last_active_at == None)
            )
        )
        inactive_users = inactive_users_result.scalars().all()
        
        for user in inactive_users:
            # Check if they already have a recent inactivity nudge
            recent_nudge_result = await db.execute(
                select(Nudge).filter(
                    Nudge.user_id == user.id,
                    Nudge.type == "inactivity",
                    Nudge.shown_at >= datetime.utcnow() - timedelta(days=1)
                )
            )
            recent_nudge = recent_nudge_result.scalars().first()
            
            if not recent_nudge:
                nudge = Nudge(
                    user_id=user.id,
                    type="inactivity",
                    trigger_context={
                        "days_inactive": inactivity_limit,
                        "last_active": user.last_active_at.isoformat() if user.last_active_at else "never"
                    },
                    cooldown_until=datetime.utcnow() + timedelta(days=3)
                )
                db.add(nudge)
        
        if inactive_users:
            await db.commit()
