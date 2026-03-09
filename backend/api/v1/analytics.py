"""Analytics and settings routes."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text
from pydantic import BaseModel
from typing import Optional

from db.session import get_db
from models.schedule import PublishedPost
from models.content import ContentPiece
from models.user import User
from core.deps import get_current_user
from core.config import settings as app_settings

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary")
async def get_analytics_summary(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Dashboard summary stats."""
    total_content = await db.execute(select(func.count(ContentPiece.id)))
    approved = await db.execute(select(func.count(ContentPiece.id)).where(ContentPiece.status == "approved"))
    published = await db.execute(select(func.count(ContentPiece.id)).where(ContentPiece.status == "published"))
    pending = await db.execute(select(func.count(ContentPiece.id)).where(ContentPiece.status == "pending"))

    return {
        "total_content_generated": total_content.scalar(),
        "approved": approved.scalar(),
        "published": published.scalar(),
        "pending_review": pending.scalar(),
    }


@router.get("/platform-stats")
async def get_platform_stats(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Published post metrics grouped by platform."""
    result = await db.execute(
        select(
            PublishedPost.platform,
            func.count(PublishedPost.id).label("posts"),
            func.sum(PublishedPost.likes).label("total_likes"),
            func.sum(PublishedPost.impressions).label("total_impressions"),
        ).group_by(PublishedPost.platform)
    )
    rows = result.all()
    return [
        {
            "platform": row.platform,
            "posts": row.posts,
            "total_likes": row.total_likes or 0,
            "total_impressions": row.total_impressions or 0,
        }
        for row in rows
    ]
