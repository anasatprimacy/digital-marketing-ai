import asyncio
from app.workers.celery_app import celery_app
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.domain import Post
from app.services.social.linkedin_client import linkedin_client
from app.services.social.facebook_client import facebook_client
from app.services.social.instagram_client import instagram_client

async def _publish_async(post_id: int):
    """Async IO wrapper to handle the DB fetch and API invocation."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Post).where(Post.id == post_id))
        post = result.scalar_one_or_none()
        
        if not post:
            return {"status": "failed", "reason": f"Post {post_id} not found."}
            
        platform = post.platform.lower()
        api_result = None
        
        try:
            if platform == "linkedin":
                api_result = await linkedin_client.publish_text_post(post.content)
            elif platform == "facebook":
                api_result = await facebook_client.publish_post(post.content)
            elif platform == "instagram":
                # Fallback to empty string if no image URL exists
                api_result = await instagram_client.publish_image_post(post.content, post.image_url or "")
            else:
                return {"status": "failed", "reason": f"Platform '{platform}' unsupported."}
                
            post.status = "published"
            await session.commit()
            return {"status": "success", "platform_response": api_result}
            
        except Exception as e:
            post.status = "failed"
            await session.commit()
            return {"status": "failed", "reason": str(e)}

@celery_app.task(name="app.workers.publish_tasks.task_publish_post")
def task_publish_post(post_id: int):
    """
    Celery background worker task for publishing. 
    It bridges synchronous Celery execution with the AsyncIO API wrappers.
    """
    import logging
    logging.info(f"Starting background publish job for Post ID: {post_id}")
    return asyncio.run(_publish_async(post_id))
