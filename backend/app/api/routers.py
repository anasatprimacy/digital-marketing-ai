from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.api.schemas import (
    TopicRequest, TopicResponse, PostGenerateRequest, PostResponse, 
    ImageGenerateRequest, ApprovePostRequest, PublishPostRequest, ErrorResponse,
    TriggerAutomationRequest
)
from app.db.session import get_db
from app.services import (
    trend_detection_service, content_generation_service, 
    image_generation_service, approval_service, publishing_service
)
from app.models.domain import Post
from app.workers.orchestration_tasks import run_daily_orchestration

router = APIRouter()

# Simple Dependency for Mock Auth
async def verify_auth_token():
    # In a real app, verify JWT here
    return True

@router.get("/suggest-topics", response_model=List[TopicResponse], dependencies=[Depends(verify_auth_token)])
async def suggest_topics(query: str = None, count: int = 5):
    """Get topic suggestions based on current trends."""
    return await trend_detection_service.suggest_topics(query=query, count=count)

@router.post("/generate-topic", response_model=List[TopicResponse], dependencies=[Depends(verify_auth_token)])
async def generate_topic(request: TopicRequest):
    """Explicitly generate a set of topics for a query."""
    return await trend_detection_service.suggest_topics(query=request.query, count=request.count)

@router.post("/generate-post", response_model=PostResponse, dependencies=[Depends(verify_auth_token)])
async def generate_post(request: PostGenerateRequest, db: AsyncSession = Depends(get_db)):
    """Generate social media post copy (+ optional image)."""
    if not request.theme and not request.topic_id:
        raise HTTPException(status_code=400, detail="Must provide either topic_id or theme")
    
    theme = request.theme or f"Topic ID {request.topic_id}"
    
    # Generate text
    content = await content_generation_service.generate_post(theme=theme, platform=request.platform)
    
    image_url = None
    if request.include_image:
        image_url = await image_generation_service.generate_image(prompt=f"A marketing visual for: {theme}")
    
    # Save to DB
    new_post = Post(
        topic_id=request.topic_id,
        content=content,
        image_url=image_url,
        platform=request.platform,
        status="pending_approval"
    )
    db.add(new_post)
    await db.commit()
    await db.refresh(new_post)
    
    return new_post

@router.post("/generate-blog", response_model=PostResponse, dependencies=[Depends(verify_auth_token)])
async def generate_blog(request: PostGenerateRequest, db: AsyncSession = Depends(get_db)):
    """Generate a long-form blog post. Re-uses Post mechanisms but with a 'blog' platform flag."""
    # Force platform for blogs
    request.platform = "blog"
    return await generate_post(request, db)

@router.post("/generate-image", response_model=dict, dependencies=[Depends(verify_auth_token)])
async def generate_image(request: ImageGenerateRequest, db: AsyncSession = Depends(get_db)):
    """Generate a branded marketing visual strictly based on platform and brand_style."""
    url = await image_generation_service.generate_image(
        topic=request.topic,
        platform=request.platform,
        brand_style=request.brand_style
    )
    
    # Optional logic to link to post_id if provided
    return {"image_url": url, "post_id": request.post_id}

@router.post("/approve-post", response_model=dict, dependencies=[Depends(verify_auth_token)])
async def approve_post(request: ApprovePostRequest, db: AsyncSession = Depends(get_db)):
    """Human-in-the-loop approval endpoint."""
    status_str = "approved" if request.approved else "rejected"
    result = await approval_service.update_approval_status(
        db=db, 
        post_id=request.post_id, 
        status=status_str, 
        comments=request.comments
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="Post not found")
        
    return {"status": "success", "post_id": request.post_id, "new_status": status_str}

@router.post("/publish-post", response_model=dict, dependencies=[Depends(verify_auth_token)])
async def publish_post(request: PublishPostRequest, db: AsyncSession = Depends(get_db)):
    """
    Dispatches a post for publishing. Supports both immediate execution 
    and delayed scheduling if 'scheduled_time' is provided via the payload.
    """
    post_id = request.post_id
    # We pass scheduled_time to the service level to be handled by Celery.
    # Assumes we update the schema to support scheduled_time
    
    # In order to avoid circular dependencies with schemas, we check if the attribute exists
    # Note: PublishPostRequest schema should be updated to accept scheduled_for
    scheduled_time = getattr(request, 'scheduled_for', None)
    
    result_msg = await publishing_service.publish_post(post_id=post_id, scheduled_time=scheduled_time)
    
    return {"status": "success", "message": result_msg, "post_id": post_id}

@router.post("/trigger-automation", response_model=dict, dependencies=[Depends(verify_auth_token)])
async def trigger_automation(request: TriggerAutomationRequest):
    """Manually trigger the daily autonomous orchestration pipeline."""
    # Dispatch to Celery
    task = run_daily_orchestration.delay(platform=request.platform)
    return {"status": "success", "message": "Automation pipeline triggered.", "task_id": task.id}
