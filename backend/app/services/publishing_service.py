from datetime import datetime
from typing import Optional
from app.workers.publish_tasks import task_publish_post

class PublishingService:
    @staticmethod
    async def publish_post(post_id: int, scheduled_time: Optional[datetime] = None) -> str:
        """
        Dispatches a post to be published via the Social API Celery workers.
        If scheduled_time is provided, Celery delays execution until then.
        """
        if scheduled_time:
            # Dispatch to Celery queue with an ETA
            task = task_publish_post.apply_async(args=[post_id], eta=scheduled_time)
            print(f"Scheduled Post {post_id} for {scheduled_time} (Task ID: {task.id})")
            return f"Post scheduled for {scheduled_time}"
            
        else:
            # Dispatch to Celery queue immediately
            task = task_publish_post.delay(post_id)
            print(f"Dispatched Immediate Post {post_id} (Task ID: {task.id})")
            return "Post dispatched for immediate publishing"

publishing_service = PublishingService()
