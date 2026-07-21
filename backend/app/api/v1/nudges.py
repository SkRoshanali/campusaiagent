from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from app.core.database import get_db
from app.models.user import User
from app.models.nudge import Nudge
from app.schemas.nudge import NudgeResponse, NudgeRespondRequest
from app.api.deps import get_current_user

router = APIRouter()

@router.get("/pending", response_model=List[NudgeResponse])
async def get_pending_nudges(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Fetch nudges that haven't been responded to, and cooldown has expired or is null
    now = datetime.utcnow()
    result = await db.execute(
        select(Nudge)
        .filter(
            Nudge.user_id == current_user.id,
            Nudge.user_response == None,
            (Nudge.cooldown_until == None) | (Nudge.cooldown_until <= now)
        )
        .order_by(Nudge.id.desc())
    )
    nudges = result.scalars().all()
    
    # Mark them as shown
    for nudge in nudges:
        if not nudge.shown_at:
            nudge.shown_at = now
    await db.commit()
    
    return nudges

@router.post("/{nudge_id}/respond", response_model=NudgeResponse)
async def respond_to_nudge(
    nudge_id: int,
    request: NudgeRespondRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Nudge).filter(
            Nudge.id == nudge_id, 
            Nudge.user_id == current_user.id
        )
    )
    nudge = result.scalars().first()
    if not nudge:
        raise HTTPException(status_code=404, detail="Nudge not found")
        
    nudge.user_response = request.response
    
    if request.response == "switch" and request.target_course_id:
        # Logic to actually switch course (could call auth logic, or just update user directly)
        current_user.active_course_id = request.target_course_id
        
    await db.commit()
    await db.refresh(nudge)
    return nudge
