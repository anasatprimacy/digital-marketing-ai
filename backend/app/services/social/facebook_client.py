import httpx
from app.config.settings import settings

class FacebookClient:
    """Wrapper for the official Meta Facebook Graph API."""
    
    BASE_URL = "https://graph.facebook.com/v19.0"

    @staticmethod
    async def publish_post(content: str) -> dict:
        """Publishes a text feed post natively to a Facebook Page."""
        
        if not settings.FB_PAGE_ACCESS_TOKEN or not settings.FB_PAGE_ID:
            raise ValueError("Facebook credentials not configured.")
            
        url = f"{FacebookClient.BASE_URL}/{settings.FB_PAGE_ID}/feed"
        
        payload = {
            "message": content,
            "access_token": settings.FB_PAGE_ACCESS_TOKEN
        }

        # Actual API logic
        # async with httpx.AsyncClient() as client:
        #     res = await client.post(url, data=payload)
        #     res.raise_for_status()
        #     return res.json()
        
        # Simulate successful API response for testing
        print(f"Executing [Mock] Facebook API Post to {url}")
        return {"id": f"{settings.FB_PAGE_ID}_simulated123", "status": "published"}

facebook_client = FacebookClient()
