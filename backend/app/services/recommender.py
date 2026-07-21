from datetime import datetime, timedelta
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.roadmap import RoadmapTopic, Problem
from app.models.progress import UserProgress
from app.models.recommendation import RecommendationLog

async def get_next_recommendation(user_id: int, course_id: int, db: AsyncSession):
    # Fetch topics for the course ordered
    topics_result = await db.execute(
        select(RoadmapTopic)
        .filter(RoadmapTopic.course_id == course_id)
        .order_by(RoadmapTopic.order_index)
    )
    topics = topics_result.scalars().all()
    if not topics:
        return None

    for topic in topics:
        # Check completion of this topic
        topic_probs_res = await db.execute(
            select(Problem)
            .filter(Problem.topic_id == topic.id)
            .order_by(Problem.order_index)
        )
        topic_problems = topic_probs_res.scalars().all()
        if not topic_problems:
            continue
            
        prob_ids = [p.id for p in topic_problems]
        prog_res = await db.execute(
            select(UserProgress)
            .filter(
                UserProgress.user_id == user_id,
                UserProgress.problem_id.in_(prob_ids)
            )
        )
        progresses = prog_res.scalars().all()
        prog_map = {p.problem_id: p for p in progresses}
        
        completed_count = sum(1 for p in progresses if p.status == "completed")
        completion_ratio = completed_count / len(topic_problems)
        
        if completion_ratio < 1.0:
            # Topic not fully complete, evaluate rules
            
            # Rule 3: Stuck in progress?
            for p in topic_problems:
                prog = prog_map.get(p.id)
                if prog and prog.status == "in_progress":
                    if prog.updated_at and prog.updated_at < datetime.utcnow() - timedelta(days=3):
                        # Recommend an easier problem in the same topic if available
                        easier_probs = [
                            ep for ep in topic_problems 
                            if ep.difficulty == "easy" and ep.id != p.id and (not prog_map.get(ep.id) or prog_map.get(ep.id).status != "completed")
                        ]
                        if easier_probs:
                            return await _create_rec(db, user_id, course_id, easier_probs[0], "stuck_fallback")
            
            # Rule 2: If topic is >=80% complete, nudge to next topic
            if completion_ratio >= 0.8:
                next_topic_idx = topics.index(topic) + 1
                if next_topic_idx < len(topics):
                    next_topic = topics[next_topic_idx]
                    next_probs_res = await db.execute(
                        select(Problem).filter(Problem.topic_id == next_topic.id).order_by(Problem.order_index)
                    )
                    next_probs = next_probs_res.scalars().all()
                    # Find first uncompleted problem in next topic
                    for np in next_probs:
                        np_prog_res = await db.execute(
                            select(UserProgress).filter(UserProgress.user_id == user_id, UserProgress.problem_id == np.id)
                        )
                        np_prog = np_prog_res.scalars().first()
                        if not np_prog or np_prog.status != "completed":
                            return await _create_rec(db, user_id, course_id, np, "topic_mostly_complete")
                            
            # Rule 1: Recommend next unsolved problem in current topic
            for p in topic_problems:
                prog = prog_map.get(p.id)
                if not prog or prog.status != "completed":
                    return await _create_rec(db, user_id, course_id, p, "next_in_topic")
                    
    # If all topics are completed, no recommendation.
    return None
    
async def _create_rec(db: AsyncSession, user_id: int, course_id: int, problem: Problem, reason: str):
    rec = RecommendationLog(
        user_id=user_id,
        course_id=course_id,
        problem_id=problem.id,
        reason=reason
    )
    db.add(rec)
    await db.commit()
    await db.refresh(rec)
    return {
        "problem": problem,
        "reason": reason,
        "course_id": course_id,
        "was_followed": False
    }
