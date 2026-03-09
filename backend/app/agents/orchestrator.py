import logging
from app.services.trend_detection_service import trend_detection_service
from app.services.content_generation_service import ContentGenerationService
from app.services.image_generation_service import image_generation_service
from app.db.session import AsyncSessionLocal
from app.models.domain import Post

logger = logging.getLogger(__name__)

class OrchestrationAgent:
    @staticmethod
    async def execute_daily_pipeline(platform: str = "linkedin", brand_style: str = "Corporate Modern") -> dict:
        """
        Master orchestration script. 
        1. Scan trends
        2. Suggest top topic
        3. Generate content
        4. Generate image
        5. Send to approval queue (Save in DB as 'pending_approval')
        """
        logger.info(f"Starting orchestration pipeline for platform: {platform}")
        
        # 1. Scan Trends & 2. Suggest Topic
        topics = await trend_detection_service.suggest_topics(count=1)
        if not topics:
            raise Exception("Trend detection yielded no topics.")
        
        target_topic = topics[0].theme
        logger.info(f"Selected Topic: {target_topic}")
        
        # 3. Generate Content
        content_service = ContentGenerationService()
        generated_text = await content_service.generate_post(theme=target_topic, platform=platform)
        logger.info(f"Generated text content.")
        
        # 4. Generate Image
        image_url = None
        try:
            image_url = await image_generation_service.generate_image(
                topic=target_topic,
                platform=platform,
                brand_style=brand_style
            )
            logger.info("Generated image.")
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            
        # 5. Send to approval queue (DB Save)
        async with AsyncSessionLocal() as session:
            new_post = Post(
                content=generated_text,
                image_url=image_url,
                platform=platform,
                status="pending_approval"
            )
            session.add(new_post)
            await session.commit()
            await session.refresh(new_post)
            
            logger.info(f"Pipeline complete. Post #{new_post.id} sent to approval queue.")
            return {"post_id": new_post.id, "topic": target_topic, "status": "pending_approval"}

orchestration_agent = OrchestrationAgent()
