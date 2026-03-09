from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Boolean
from app.db.session import Base
from pgvector.sqlalchemy import Vector

class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    source_metadata = Column(JSON, nullable=True)
    embedding = Column(Vector(1536))  # OpenAI text-embedding-3-small dimension
    created_at = Column(DateTime, default=datetime.utcnow)

class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    theme = Column(String, index=True)
    description = Column(Text, nullable=True)
    source = Column(String, default="manual")  # e.g. "trend_engine", "manual"
    engagement_prediction = Column(Integer, default=50)
    created_at = Column(DateTime, default=datetime.utcnow)


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, nullable=True)
    content = Column(Text, nullable=False)
    image_url = Column(String, nullable=True)
    platform = Column(String, nullable=False)  # e.g., "linkedin", "instagram"
    status = Column(String, default="draft")   # draft, pending_approval, approved, published, rejected
    scheduled_for = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Store LLM prompt metadata or generation config
    metadata_json = Column(JSON, nullable=True)


class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, nullable=False)
    reviewed_by = Column(String, nullable=True)
    comments = Column(Text, nullable=True)
    status = Column(String, default="pending")  # pending, approved, rejected
    created_at = Column(DateTime, default=datetime.utcnow)
