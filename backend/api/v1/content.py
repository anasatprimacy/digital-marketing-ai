"""Content generation and management API routes."""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from db.session import get_db
from models.content import ContentPiece
from models.user import User
from schemas.content import ContentGenerateRequest, ContentPieceOut
from core.deps import get_current_user
from workers.tasks.content_tasks import generate_content_batch

router = APIRouter(prefix="/content", tags=["Content"])


@router.post("/generate", response_model=dict)
async def generate_content(
    payload: ContentGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Trigger async multi-platform content generation.
    Returns task IDs — check /content/list for results.
    """
    task = generate_content_batch.delay(
        topic_id=str(payload.topic_id) if payload.topic_id else None,
        topic_text=payload.topic_text,
        platforms=payload.platforms,
        generate_image=payload.generate_image,
        tone_override=payload.tone_override,
        user_id=str(current_user.id),
    )
    return {
        "message": "Content generation started",
        "task_id": task.id,
        "platforms": payload.platforms,
    }


@router.get("/list", response_model=List[ContentPieceOut])
async def list_content(
    status: str | None = None,
    platform: str | None = None,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """List all content pieces with optional filters."""
    query = select(ContentPiece).order_by(desc(ContentPiece.created_at)).limit(limit).offset(offset)
    if status:
        query = query.where(ContentPiece.status == status)
    if platform:
        query = query.where(ContentPiece.platform == platform)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{content_id}", response_model=ContentPieceOut)
async def get_content(
    content_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(ContentPiece).where(ContentPiece.id == content_id))
    piece = result.scalar_one_or_none()
    if not piece:
        raise HTTPException(status_code=404, detail="Content not found")
    return piece


@router.delete("/{content_id}", status_code=204)
async def delete_content(
    content_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(ContentPiece).where(ContentPiece.id == content_id))
    piece = result.scalar_one_or_none()
    if not piece:
        raise HTTPException(status_code=404, detail="Content not found")
    await db.delete(piece)
    await db.commit()
