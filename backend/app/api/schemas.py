from typing import Optional, List, Any
from pydantic import BaseModel, Field
from datetime import datetime


class TopicRequest(BaseModel):
    query: Optional[str] = Field(None, description="Optional manual query or keyword to guide topic generation")
    count: int = Field(5, description="Number of topics to suggest")

class TopicResponse(BaseModel):
    id: Optional[int]
    theme: str
    description: str
    engagement_prediction: int

class PostGenerateRequest(BaseModel):
    topic_id: Optional[int] = Field(None, description="ID of a pre-generated topic")
    theme: Optional[str] = Field(None, description="Manual theme if no topic ID is provided")
    platform: str = Field(..., description="E.g., linkedin, instagram, facebook")
    include_image: bool = Field(True, description="Whether to also generate an image prompt/image")

class PostResponse(BaseModel):
    id: int
    content: str
    image_url: Optional[str]
    platform: str
    status: str
    created_at: datetime
    
class ImageGenerateRequest(BaseModel):
    topic: str = Field(..., description="The main subject of the image")
    platform: str = Field(..., description="E.g., linkedin_banner, social_media_graphic, service_promotion")
    brand_style: str = Field(..., description="E.g., Corporate Modern, Tech Minimalist")
    post_id: Optional[int] = Field(None, description="Optional associated post ID")

class ApprovePostRequest(BaseModel):
    post_id: int
    approved: bool
    comments: Optional[str] = None
    scheduled_for: Optional[datetime] = None

class PublishPostRequest(BaseModel):
    post_id: int
    scheduled_for: Optional[datetime] = Field(None, description="Optional time to schedule the Celery task")
    
class ErrorResponse(BaseModel):
    detail: str

class TriggerAutomationRequest(BaseModel):
    platform: str = Field("linkedin", description="Target platform for automation")
