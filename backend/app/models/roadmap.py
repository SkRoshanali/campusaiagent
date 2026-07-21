from sqlalchemy import String, Integer, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class RoadmapTopic(Base):
    __tablename__ = "roadmap_topics"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    course_id: Mapped[int] = mapped_column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    slug: Mapped[str] = mapped_column(String, index=True, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=1)
    parent_topic_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("roadmap_topics.id", ondelete="SET NULL"), nullable=True)
    
    # Relationships
    course = relationship("Course", back_populates="topics")
    problems = relationship("Problem", back_populates="topic", cascade="all, delete-orphan")
    
    # Self-referential hierarchy (optional, but in schema)
    parent = relationship("RoadmapTopic", remote_side=[id], backref="subtopics")


class Problem(Base):
    __tablename__ = "problems"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    topic_id: Mapped[int] = mapped_column(Integer, ForeignKey("roadmap_topics.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    difficulty: Mapped[str] = mapped_column(String, default="easy")  # easy, medium, hard
    external_url: Mapped[str] = mapped_column(String, nullable=False)
    tags: Mapped[list | dict] = mapped_column(JSON, default=list)  # Stored as JSON
    order_index: Mapped[int] = mapped_column(Integer, default=1)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=15)
    
    # Relationships
    topic = relationship("RoadmapTopic", back_populates="problems")
    user_progress = relationship("UserProgress", back_populates="problem", cascade="all, delete-orphan")
