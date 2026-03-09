"""Scheduling and publishing API routes."""
from typing import List
from uuid import UUID
from datetime import timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from db.session import get_db
from models.schedule import ScheduledPost, PublishedPost
from models.content import ContentPiece
from models.user import User
from schemas.content import ScheduleCreateRequest, ScheduledPostOut, PublishedPostOut
from core.deps import get_current_user
from workers.tasks.publish_tasks import publish_content

router = APIRouter(prefix="/schedule", tags=["Scheduling"])


@router.post("/", response_model=ScheduledPostOut)
async def schedule_post(
    payload: ScheduleCreateRequest,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Schedule an approved content piece for publishing."""
    # Validate content exists and is approved
    result = await db.execute(select(ContentPiece).where(ContentPiece.id == payload.content_id))
    piece = result.scalar_one_or_none()
    if not piece:
        raise HTTPException(status_code=404, detail="Content not found")
    if piece.status != "approved":
        raise HTTPException(status_code=400, detail="Content must be approved before scheduling")

    # Calculate countdown for Celery ETA
    now = payload.scheduled_for.replace(tzinfo=timezone.utc)
    eta = payload.scheduled_for

    # Create schedule record
    scheduled = ScheduledPost(
        content_id=payload.content_id,
        scheduled_for=payload.scheduled_for,
        platform=payload.platform,
        status="scheduled",
    )
    db.add(scheduled)
    await db.commit()
    await db.refresh(scheduled)

    # Dispatch Celery task with ETA
    task = publish_content.apply_async(
        kwargs={"scheduled_post_id": str(scheduled.id)},
        eta=eta,
    )
    scheduled.celery_task_id = task.id
    piece.status = "scheduled"
    await db.commit()
    return scheduled


@router.get("/calendar", response_model=List[ScheduledPostOut])
async def get_calendar(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Return all scheduled posts for calendar view."""
    result = await db.execute(
        select(ScheduledPost).where(ScheduledPost.status == "scheduled")
    )
    return result.scalars().all()


@router.delete("/{schedule_id}", status_code=204)
async def cancel_schedule(
    schedule_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(ScheduledPost).where(ScheduledPost.id == schedule_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Schedule not found")
    post.status = "cancelled"
    await db.commit()


publish_router = APIRouter(prefix="/publish", tags=["Publishing"])


@publish_router.post("/{content_id}/now", response_model=dict)
async def publish_now(
    content_id: UUID,
    platform: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Publish content immediately to a platform."""
    result = await db.execute(select(ContentPiece).where(ContentPiece.id == content_id))
    piece = result.scalar_one_or_none()
    if not piece:
        raise HTTPException(status_code=404, detail="Content not found")

    task = publish_content.delay(content_id=str(content_id), platform=platform)
    return {"message": "Publishing triggered", "task_id": task.id}


@publish_router.get("/history", response_model=List[PublishedPostOut])
async def get_publish_history(
    platform: str | None = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(PublishedPost).order_by(PublishedPost.published_at.desc()).limit(limit)
    if platform:
        query = query.where(PublishedPost.platform == platform)
    result = await db.execute(query)
    return result.scalars().all()
