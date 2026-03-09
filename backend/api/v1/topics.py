"""Topics API routes — AI trend suggestions + manual topic management."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from db.session import get_db
from models.content import ContentTopic
from schemas.content import TopicCreate, TopicOut
from core.deps import get_current_user
from models.user import User
from workers.tasks.content_tasks import refresh_trends

router = APIRouter(prefix="/topics", tags=["Topics"])


@router.get("/suggestions", response_model=List[TopicOut])
async def get_topic_suggestions(
    limit: int = 20,
    source: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Return AI-suggested trending topics, optionally filtered by source."""
    query = select(ContentTopic).order_by(desc(ContentTopic.relevance_score)).limit(limit)
    if source:
        query = query.where(ContentTopic.source == source)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/generate", response_model=dict)
async def trigger_topic_generation(
    background_tasks: BackgroundTasks,
    _: User = Depends(get_current_user),
):
    """Trigger async trend scraping and AI topic suggestion pipeline."""
    background_tasks.add_task(refresh_trends.delay)
    return {"message": "Topic generation triggered. Check back in 60 seconds."}


@router.post("/manual", response_model=TopicOut)
async def create_manual_topic(
    payload: TopicCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Create a topic manually."""
    topic = ContentTopic(**payload.model_dump(), source="manual", relevance_score=1.0)
    db.add(topic)
    await db.commit()
    await db.refresh(topic)
    return topic


@router.delete("/{topic_id}", status_code=204)
async def delete_topic(
    topic_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(ContentTopic).where(ContentTopic.id == topic_id))
    topic = result.scalar_one_or_none()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    await db.delete(topic)
    await db.commit()
