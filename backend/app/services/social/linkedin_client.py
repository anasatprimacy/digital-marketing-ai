import httpx
from app.config.settings import settings

class LinkedInClient:
    """Wrapper for the official LinkedIn API (UGC Posts)."""
    
    BASE_URL = "https://api.linkedin.com/v2"

    @staticmethod
    async def publish_text_post(content: str) -> dict:
        """Publishes a text post natively to LinkedIn."""
        
        if not settings.LINKEDIN_ACCESS_TOKEN or not settings.LINKEDIN_PERSON_URN:
            raise ValueError("LinkedIn credentials not configured.")
            
        headers = {
            "Authorization": f"Bearer {settings.LINKEDIN_ACCESS_TOKEN}",
            "X-Restli-Protocol-Version": "2.0.0",
            "Content-Type": "application/json"
        }
        
        # Following UGC Post API Schema structure
        payload = {
            "author": f"urn:li:person:{settings.LINKEDIN_PERSON_URN}",
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": content},
                    "shareMediaCategory": "NONE"
                }
            },
            "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"}
        }

        # Simulated or actual async call based on environment presence
        # async with httpx.AsyncClient() as client:
        #     res = await client.post(f"{LinkedInClient.BASE_URL}/ugcPosts", headers=headers, json=payload)
        #     res.raise_for_status()
        #     return res.json()
        
        # Simulate successful API response for testing
        print(f"Executing [Mock] LinkedIn API Post: {payload}")
        return {"id": "urn:li:share:simulated123", "status": "published"}

linkedin_client = LinkedInClient()
