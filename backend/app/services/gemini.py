import json
import asyncio
from typing import AsyncGenerator
import google.generativeai as genai
from google.ai.generativelanguage import Tool
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.config import settings
from app.models.user import User
from app.models.course import Course
from app.models.roadmap import RoadmapTopic
from app.services.recommender import get_next_recommendation

if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "YOUR_GEMINI_API_KEY_HERE":
    genai.configure(api_key=settings.GEMINI_API_KEY)

# Define tool schemas for Gemini - simplified format
# TODO: Implement proper tool integration with Gemini API
gemini_tools = []

async def build_system_prompt(user: User, db: AsyncSession) -> str:
    # Gather context
    active_course_name = "None"
    if user.active_course_id:
        course_res = await db.execute(select(Course).filter(Course.id == user.active_course_id))
        course = course_res.scalars().first()
        if course:
            active_course_name = course.name

    return f"""You are the learning mentor inside CodePath. The user is currently working on **{active_course_name}**. 
Their current streak is {user.streak_count} days.
Your job: recommend what to do next, explain concepts clearly, and give *hints*, never full solutions to problems they haven't solved. 
If they ask to switch tracks, confirm and call the switch_active_course function. 
Keep responses concise, friendly, and encouraging. 
When recommending a problem, always use the get_recommended_problem function rather than inventing one.
Always format your explanations using Markdown. Do not give the full solution code unless the user has already solved it and asks for an alternative approach.
"""

async def stream_chat_response(
    user: User, 
    message: str, 
    history: list, 
    db: AsyncSession
) -> AsyncGenerator[str, None]:
    
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        yield "data: " + json.dumps({"text": "Error: Gemini API key is not configured. Please add it to the backend .env file.", "function_call": None}) + "\n\n"
        return

    system_instruction = await build_system_prompt(user, db)
    
    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash',
        tools=gemini_tools,
        system_instruction=system_instruction
    )
    
    # Convert our history format to Gemini format
    gemini_history = []
    for msg in history:
        role = "user" if msg.role == "user" else "model"
        gemini_history.append({"role": role, "parts": [msg.content or ""]})
        
    chat = model.start_chat(history=gemini_history)
    
    try:
        response = chat.send_message(message, stream=True)
        for chunk in response:
            if chunk.function_calls:
                # Handle tool calls
                for tool_call in chunk.function_calls:
                    tool_name = tool_call.name
                    tool_args = {field.name: field.value for field in tool_call.args}
                    
                    # Execute the function and get result
                    tool_result = await execute_tool(tool_name, tool_args, user, db)
                    
                    yield "data: " + json.dumps({"text": "", "function_call": {"name": tool_name, "result": tool_result}}) + "\n\n"
                    
            elif chunk.text:
                yield "data: " + json.dumps({"text": chunk.text, "function_call": None}) + "\n\n"
                
            await asyncio.sleep(0.01)
            
    except Exception as e:
        yield "data: " + json.dumps({"text": f"An error occurred: {str(e)}", "function_call": None}) + "\n\n"


async def execute_tool(tool_name: str, args: dict, user: User, db: AsyncSession) -> dict:
    """Execute backend tool functions for Gemini to use."""
    
    if tool_name == "get_recommended_problem":
        if not user.active_course_id:
            return {"error": "No active course selected"}
        try:
            rec = await get_next_recommendation(user.id, user.active_course_id, db)
            if rec:
                problem = rec["problem"]
                return {
                    "problem_title": problem.title,
                    "problem_difficulty": problem.difficulty,
                    "problem_url": problem.external_url,
                    "topic": problem.topic.name if hasattr(problem, 'topic') else "Unknown",
                    "reason": rec["reason"]
                }
            return {"error": "No more problems to recommend"}
        except Exception as e:
            return {"error": str(e)}
            
    elif tool_name == "switch_active_course":
        course_id = args.get("course_id")
        if not course_id:
            return {"error": "course_id is required"}
        try:
            course_result = await db.execute(select(Course).filter(Course.id == course_id))
            course = course_result.scalars().first()
            if not course:
                return {"error": "Course not found"}
            
            user.active_course_id = course_id
            await db.commit()
            return {"success": True, "message": f"Switched to {course.name}"}
        except Exception as e:
            return {"error": str(e)}
            
    elif tool_name == "list_available_courses":
        try:
            courses_result = await db.execute(select(Course).filter(Course.is_active == True))
            courses = courses_result.scalars().all()
            return {
                "courses": [
                    {"id": c.id, "name": c.name, "slug": c.slug, "description": c.description}
                    for c in courses
                ]
            }
        except Exception as e:
            return {"error": str(e)}
            
    elif tool_name == "get_user_progress":
        if not user.active_course_id:
            return {"error": "No active course selected"}
        try:
            from app.models.course import Course, UserCourseEnrollment
            from app.models.roadmap import Problem
            from app.models.progress import UserProgress
            from sqlalchemy import func
            
            course_result = await db.execute(select(Course).filter(Course.id == user.active_course_id))
            course = course_result.scalars().first()
            
            if not course:
                return {"error": "Course not found"}
            
            # Get progress stats
            enrollment_result = await db.execute(
                select(UserCourseEnrollment).filter(
                    UserCourseEnrollment.user_id == user.id,
                    UserCourseEnrollment.course_id == user.active_course_id
                )
            )
            enrollment = enrollment_result.scalars().first()
            
            # Count problems solved in this course
            topics_result = await db.execute(
                select(RoadmapTopic.id).filter(RoadmapTopic.course_id == user.active_course_id)
            )
            topic_ids = topics_result.scalars().all()
            
            if topic_ids:
                solved_result = await db.execute(
                    select(func.count(UserProgress.id))
                    .join(Problem, UserProgress.problem_id == Problem.id)
                    .filter(
                        UserProgress.user_id == user.id,
                        UserProgress.status == "completed",
                        Problem.topic_id.in_(topic_ids)
                    )
                )
                solved = solved_result.scalar() or 0
                
                total_result = await db.execute(
                    select(func.count(Problem.id))
                    .join(RoadmapTopic, Problem.topic_id == RoadmapTopic.id)
                    .filter(RoadmapTopic.course_id == user.active_course_id)
                )
                total = total_result.scalar() or 0
            else:
                solved, total = 0, 0
            
            return {
                "course_name": course.name,
                "progress_percent": (solved / total * 100) if total > 0 else 0,
                "problems_solved": solved,
                "total_problems": total,
                "user_streak": user.streak_count
            }
        except Exception as e:
            return {"error": str(e)}
    
    else:
        return {"error": f"Unknown tool: {tool_name}"}
