"""
Celery publish tasks — publishes approved content to social platforms.
"""
import asyncio
from workers.celery_app import celery_app


@celery_app.task(name="workers.tasks.publish_tasks.publish_content", bind=True, max_retries=3)
def publish_content(self, scheduled_post_id: str = None, content_id: str = None, platform: str = None):
    """
    Publish a piece of content to the target social platform.
    Can be called with a scheduled_post_id (from scheduled workflow)
    or directly with content_id + platform (immediate publish).
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        result = loop.run_until_complete(
            _async_publish(scheduled_post_id, content_id, platform)
        )
        return result
    except Exception as exc:
        self.retry(exc=exc, countdown=60)
    finally:
        loop.close()


async def _async_publish(scheduled_post_id, content_id, platform):
    from db.session import AsyncSessionLocal
    from models.schedule import ScheduledPost, PublishedPost
    from models.content import ContentPiece
    from sqlalchemy import select

    async with AsyncSessionLocal() as db:
        # Resolve content and platform
        if scheduled_post_id:
            result = await db.execute(select(ScheduledPost).where(ScheduledPost.id == scheduled_post_id))
            sched = result.scalar_one_or_none()
            if not sched:
                return {"error": "Scheduled post not found"}
            content_id = str(sched.content_id)
            platform = sched.platform

        result = await db.execute(select(ContentPiece).where(ContentPiece.id == content_id))
        piece = result.scalar_one_or_none()
        if not piece:
            return {"error": "Content not found"}

        # Publish to platform
        platform_response = await _dispatch_to_platform(platform, piece)

        # Save published record
        pub = PublishedPost(
            content_id=piece.id,
            scheduled_post_id=scheduled_post_id,
            platform=platform,
            platform_post_id=platform_response.get("post_id"),
            platform_url=platform_response.get("url"),
            raw_response=platform_response,
        )
        db.add(pub)

        # Update statuses
        piece.status = "published"
        if scheduled_post_id:
            sched.status = "published"

        await db.commit()
        return {"published": True, "platform": platform, "post_id": platform_response.get("post_id")}


async def _dispatch_to_platform(platform: str, piece) -> dict:
    """Route to the correct publisher based on platform."""
    if platform == "linkedin":
        return await _publish_linkedin(piece)
    elif platform == "facebook":
        return await _publish_facebook(piece)
    elif platform == "instagram":
        return await _publish_instagram(piece)
    else:
        return {"post_id": "local_only", "url": None, "note": f"Platform {platform} not yet integrated"}


async def _publish_linkedin(piece) -> dict:
    """Publish to LinkedIn using UGC Post API v2."""
    import httpx
    from core.config import settings

    access_token = getattr(settings, "LINKEDIN_ACCESS_TOKEN", "")
    if not access_token:
        return {"post_id": None, "error": "LinkedIn access token not configured"}

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
    }

    # Get LinkedIn person URN
    async with httpx.AsyncClient() as client:
        me = await client.get("https://api.linkedin.com/v2/me", headers=headers)
        person_urn = f"urn:li:person:{me.json().get('id')}"

        post_body = {
            "author": person_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": piece.body},
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
        }

        response = await client.post(
            "https://api.linkedin.com/v2/ugcPosts",
            headers=headers,
            json=post_body,
            timeout=30,
        )
        if response.status_code == 201:
            post_id = response.headers.get("x-restli-id", "")
            return {"post_id": post_id, "url": f"https://www.linkedin.com/feed/update/{post_id}"}
        else:
            return {"post_id": None, "error": response.text}


async def _publish_facebook(piece) -> dict:
    """Publish to Facebook Page using Graph API."""
    import httpx
    from core.config import settings

    if not settings.FACEBOOK_ACCESS_TOKEN or not settings.FACEBOOK_PAGE_ID:
        return {"post_id": None, "error": "Facebook credentials not configured"}

    url = f"https://graph.facebook.com/v18.0/{settings.FACEBOOK_PAGE_ID}/feed"
    payload = {
        "message": piece.body,
        "access_token": settings.FACEBOOK_ACCESS_TOKEN,
    }

    async with httpx.AsyncClient() as client:
        r = await client.post(url, data=payload, timeout=30)
        data = r.json()
        post_id = data.get("id")
        return {
            "post_id": post_id,
            "url": f"https://facebook.com/{post_id}" if post_id else None,
            "error": data.get("error"),
        }


async def _publish_instagram(piece) -> dict:
    """
    Publish to Instagram Business Account via Facebook Graph API.
    Requires image URL (Instagram posts must have media).
    """
    import httpx
    from core.config import settings

    if not settings.INSTAGRAM_BUSINESS_ACCOUNT_ID or not settings.FACEBOOK_ACCESS_TOKEN:
        return {"post_id": None, "error": "Instagram credentials not configured"}

    ig_id = settings.INSTAGRAM_BUSINESS_ACCOUNT_ID
    token = settings.FACEBOOK_ACCESS_TOKEN
    base = "https://graph.facebook.com/v18.0"

    if not piece.image_url:
        return {"post_id": None, "error": "Instagram requires an image"}

    async with httpx.AsyncClient() as client:
        # Step 1: Create media container
        media_res = await client.post(
            f"{base}/{ig_id}/media",
            params={
                "image_url": piece.image_url,
                "caption": piece.body,
                "access_token": token,
            },
            timeout=30,
        )
        creation_id = media_res.json().get("id")

        if not creation_id:
            return {"post_id": None, "error": media_res.text}

        # Step 2: Publish the container
        pub_res = await client.post(
            f"{base}/{ig_id}/media_publish",
            params={"creation_id": creation_id, "access_token": token},
            timeout=30,
        )
        post_id = pub_res.json().get("id")
        return {"post_id": post_id, "url": None}
