"""Settings — social token management."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from db.session import get_db
from models.user import User
from core.deps import get_current_user, require_admin

router = APIRouter(prefix="/settings", tags=["Settings"])


class SocialTokensUpdate(BaseModel):
    facebook_access_token: Optional[str] = None
    facebook_page_id: Optional[str] = None
    instagram_business_account_id: Optional[str] = None
    linkedin_access_token: Optional[str] = None


@router.get("/social-tokens")
async def get_social_tokens(_: User = Depends(require_admin)):
    """Return configured social token status (masked)."""
    from core.config import settings
    return {
        "facebook": bool(settings.FACEBOOK_ACCESS_TOKEN),
        "instagram": bool(settings.INSTAGRAM_BUSINESS_ACCOUNT_ID),
        "linkedin": bool(settings.LINKEDIN_CLIENT_ID),
    }


@router.put("/social-tokens")
async def update_social_tokens(
    payload: SocialTokensUpdate,
    _: User = Depends(require_admin),
):
    """Update social media tokens (stored in .env / secrets manager in production)."""
    return {"message": "Tokens noted. Update your .env file and restart services."}


@router.get("/preferences")
async def get_preferences(_: User = Depends(get_current_user)):
    return {
        "default_tone": "professional",
        "default_platforms": ["linkedin", "facebook", "instagram"],
        "auto_approve": False,
        "daily_topic_refresh": True,
    }
