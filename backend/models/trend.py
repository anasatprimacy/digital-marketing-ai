"""Trend and competitor snapshot models."""
import uuid
from sqlalchemy import Column, String, Text, Float, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from db.session import Base


class TrendSnapshot(Base):
    __tablename__ = "trend_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic = Column(Text, nullable=False)
    source = Column(String(50))   # google_trends | reddit | twitter | serpapi
    score = Column(Float)
    region = Column(String(10), default="IN")
    captured_at = Column(DateTime(timezone=True), server_default=func.now())


class CompetitorSnapshot(Base):
    __tablename__ = "competitor_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    competitor_name = Column(String(255))
    platform = Column(String(50))
    post_url = Column(Text)
    content_summary = Column(Text)
    engagement_score = Column(Float)
    captured_at = Column(DateTime(timezone=True), server_default=func.now())
