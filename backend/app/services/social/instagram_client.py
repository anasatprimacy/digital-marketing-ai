import httpx
from app.config.settings import settings

class InstagramClient:
    """Wrapper for the official Meta Instagram Graph API."""
    
    BASE_URL = "https://graph.facebook.com/v19.0"

    @staticmethod
    async def publish_image_post(content: str, image_url: str) -> dict:
        """Publishes a photo with caption natively to an Instagram Business account."""
        
        # IG publishing is a 2-step process: Upload container, then publish container.
        
        if not settings.FB_PAGE_ACCESS_TOKEN or not settings.IG_ACCOUNT_ID:
            raise ValueError("Instagram credentials not configured.")
            
        # Step 1: Create Media Container
        container_url = f"{InstagramClient.BASE_URL}/{settings.IG_ACCOUNT_ID}/media"
        container_payload = {
            "image_url": image_url,
            "caption": content,
            "access_token": settings.FB_PAGE_ACCESS_TOKEN
        }
        
        print(f"Executing [Mock] IG API Container Creation: {container_url}")
        
        # Step 2: Publish Container
        publish_url = f"{InstagramClient.BASE_URL}/{settings.IG_ACCOUNT_ID}/media_publish"
        print(f"Executing [Mock] IG API Media Publish: {publish_url}")
        
        # Simulate API success
        return {"id": "123456789_simulated_ig", "status": "published"}

instagram_client = InstagramClient()
