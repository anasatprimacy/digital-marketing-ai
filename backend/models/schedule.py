"""Scheduling and publishing models."""
import uuid
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Integer, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from db.session import Base


class ScheduledPost(Base):
    __tablename__ = "scheduled_posts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content_id = Column(UUID(as_uuid=True), ForeignKey("content_pieces.id", ondelete="CASCADE"))
    scheduled_for = Column(DateTime(timezone=True), nullable=False)
    platform = Column(String(50), nullable=False)
    celery_task_id = Column(String(255))
    status = Column(String(50), default="scheduled")  # scheduled | cancelled | published
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PublishedPost(Base):
    __tablename__ = "published_posts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content_id = Column(UUID(as_uuid=True), ForeignKey("content_pieces.id"))
    scheduled_post_id = Column(UUID(as_uuid=True), ForeignKey("scheduled_posts.id"))
    platform = Column(String(50), nullable=False)
    platform_post_id = Column(Text)
    platform_url = Column(Text)
    published_at = Column(DateTime(timezone=True), server_default=func.now())
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    impressions = Column(Integer, default=0)
    raw_response = Column(JSONB)
