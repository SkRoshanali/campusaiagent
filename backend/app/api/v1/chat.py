from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from app.core.database import get_db
from app.models.user import User
from app.models.chat import ChatSession, ChatMessage
from app.schemas.chat import MessageCreate, MessageResponse, ChatSessionDetailResponse
from app.api.deps import get_current_user
from app.services.gemini import stream_chat_response

router = APIRouter()

@router.get("/history", response_model=List[ChatSessionDetailResponse])
async def get_chat_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.started_at.desc())
    )
    sessions = result.scalars().all()
    
    # We use selectinload or lazy load in SQLAlchemy 2.0 to fetch messages.
    # To keep it simple, we fetch the most recent session's messages
    history_resp = []
    for session in sessions:
        msg_result = await db.execute(
            select(ChatMessage)
            .filter(ChatMessage.session_id == session.id)
            .order_by(ChatMessage.created_at.asc())
        )
        messages = msg_result.scalars().all()
        history_resp.append({
            "id": session.id,
            "started_at": session.started_at,
            "messages": messages
        })
    return history_resp

@router.post("/message")
async def send_message(
    msg_in: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    print(f"DEBUG: Received message. User: {current_user.id}, Content: {msg_in.content}")
    # Find active session or create one
    result = await db.execute(
        select(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.started_at.desc())
        .limit(1)
    )
    session = result.scalars().first()
    
    if not session:
        session = ChatSession(user_id=current_user.id)
        db.add(session)
        await db.commit()
        await db.refresh(session)
        
    # Save user message
    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=msg_in.content
    )
    db.add(user_msg)
    await db.commit()
    
    # Fetch history for context (last 10 messages)
    history_result = await db.execute(
        select(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
        .limit(10)
    )
    history = history_result.scalars().all()
    
    # Stream response
    async def sse_generator():
        from app.core.database import async_session_maker
        import json
        
        bot_response_text = ""
        last_function_call = None
        
        async for chunk in stream_chat_response(current_user, msg_in.content, history, db):
            # Chunk is already formatted as "data: {...}\n\n"
            yield chunk
            
            # Parse the chunk to extract text and function calls
            try:
                # Remove "data: " prefix and parse JSON
                if chunk.startswith("data: "):
                    chunk_data = chunk[6:].strip()
                    data = json.loads(chunk_data)
                    if data.get("text"):
                        bot_response_text += data["text"]
                    if data.get("function_call"):
                        last_function_call = data["function_call"]
            except (json.JSONDecodeError, ValueError):
                # Skip malformed chunks
                pass
                
        # Save assistant message to DB after streaming is complete
        async with async_session_maker() as stream_db:
            bot_msg = ChatMessage(
                session_id=session.id,
                role="assistant",
                content=bot_response_text if bot_response_text else None,
                function_call=last_function_call
            )
            stream_db.add(bot_msg)
            await stream_db.commit()

    return StreamingResponse(sse_generator(), media_type="text/event-stream")
