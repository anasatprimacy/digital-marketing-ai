"""Pydantic schemas for Content and Topics."""
from __future__ import annotations
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel


# ── Topic Schemas ────────────────────────────────────────────
class TopicCreate(BaseModel):
    title: str
    description: Optional[str] = None
    source: str = "manual"
    tags: List[str] = []


class TopicOut(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    source: str
    relevance_score: Optional[float]
    tags: Optional[List[str]]
    is_used: bool
    suggested_at: datetime

    class Config:
        from_attributes = True


# ── Content Generation Schemas ────────────────────────────────
class ContentGenerateRequest(BaseModel):
    topic_id: Optional[UUID] = None
    topic_text: Optional[str] = None
    platforms: List[str]        # ["linkedin", "instagram", "facebook", "blog"]
    generate_image: bool = True
    tone_override: Optional[str] = None  # professional | casual | witty


class ContentPieceOut(BaseModel):
    id: UUID
    topic_id: Optional[UUID]
    platform: str
    title: Optional[str]
    body: str
    hashtags: Optional[List[str]]
    cta: Optional[str]
    image_url: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── Approval Schemas ─────────────────────────────────────────
class ApprovalRequest(BaseModel):
    action: str   # approved | rejected | revision_requested
    notes: Optional[str] = None


class ApprovalOut(BaseModel):
    id: UUID
    content_id: UUID
    reviewer_id: Optional[UUID]
    action: str
    notes: Optional[str]
    acted_at: datetime

    class Config:
        from_attributes = True


# ── Schedule Schemas ─────────────────────────────────────────
class ScheduleCreateRequest(BaseModel):
    content_id: UUID
    scheduled_for: datetime
    platform: str


class ScheduledPostOut(BaseModel):
    id: UUID
    content_id: UUID
    scheduled_for: datetime
    platform: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ── Published Post Schemas ────────────────────────────────────
class PublishedPostOut(BaseModel):
    id: UUID
    content_id: Optional[UUID]
    platform: str
    platform_post_id: Optional[str]
    platform_url: Optional[str]
    published_at: datetime
    likes: int
    comments: int
    shares: int
    impressions: int

    class Config:
        from_attributes = True
