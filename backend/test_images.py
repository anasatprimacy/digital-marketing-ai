import asyncio
import os
import sys

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.image_generation_service import image_generation_service
from app.config.settings import settings

async def test_image_generation():
    print("--- Testing Image Generation Service ---")
    
    topic = "AI Service Chatbots"
    platform = "linkedin_banner"
    brand_style = "Corporate Modern, clean lines, predominantly electric blue"
    
    print(f"\nConfiguration Engine: {settings.IMAGE_ENGINE.upper()}")
    
    try:
        # Note: Ollama must be running for prompt generation to work before image generation routes!
        result_url = await image_generation_service.generate_image(
            topic=topic,
            platform=platform,
            brand_style=brand_style
        )
        print(f"\nSuccess! Image URL / Path returned: {result_url}")
        
    except Exception as e:
        print(f"\nTest Failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_image_generation())
