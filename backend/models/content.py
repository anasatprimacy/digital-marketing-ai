"""Content topic and content piece models."""
import uuid
from sqlalchemy import Column, String, Text, Boolean, Float, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from db.session import Base


class ContentTopic(Base):
    __tablename__ = "content_topics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(Text, nullable=False)
    description = Column(Text)
    source = Column(String(50))          # ai_trend | competitor | manual
    relevance_score = Column(Float)
    tags = Column(ARRAY(Text))
    is_used = Column(Boolean, default=False)
    suggested_at = Column(DateTime(timezone=True), server_default=func.now())


class ContentPiece(Base):
    __tablename__ = "content_pieces"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic_id = Column(UUID(as_uuid=True), ForeignKey("content_topics.id"))
    platform = Column(String(50), nullable=False)  # linkedin|instagram|facebook|blog
    title = Column(Text)
    body = Column(Text, nullable=False)
    hashtags = Column(ARRAY(Text))
    cta = Column(Text)
    image_url = Column(Text)
    image_prompt = Column(Text)
    status = Column(String(50), default="pending")
    # pending | approved | rejected | scheduled | published
    generation_model = Column(String(100))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ApprovalAction(Base):
    __tablename__ = "approval_actions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content_id = Column(UUID(as_uuid=True), ForeignKey("content_pieces.id", ondelete="CASCADE"))
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    action = Column(String(50), nullable=False)  # approved | rejected | revision_requested
    notes = Column(Text)
    acted_at = Column(DateTime(timezone=True), server_default=func.now())
