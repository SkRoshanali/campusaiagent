from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class Nudge(Base):
    __tablename__ = "nudges"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)  # completed_n_problems, inactivity, topic_completed
    trigger_context: Mapped[dict] = mapped_column(JSON, default=dict)
    shown_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    user_response: Mapped[str | None] = mapped_column(String, nullable=True)  # continue, switch, dismiss
    cooldown_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="nudges")
