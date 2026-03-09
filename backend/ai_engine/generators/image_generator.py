"""
DALL-E 3 image generator with brand-aware prompts.
Saves image to local media storage (Phase 1) or S3 (Phase 2).
"""
import os
import uuid
import httpx
from pathlib import Path
from openai import AsyncOpenAI

from core.config import settings

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


BRAND_STYLE_SUFFIX = (
    " Professional digital marketing visual. Clean, modern design. "
    "Corporate technology aesthetic. High quality, photorealistic. "
    "Suitable for business social media."
)

PLATFORM_SPECS = {
    "linkedin": "1024x1024",
    "facebook": "1024x1024",
    "instagram": "1024x1024",
    "blog": "1792x1024",
}


async def generate_image(image_prompt: str, platform: str = "linkedin") -> str:
    """
    Generate an image using DALL-E 3.

    Returns:
        Local URL path to saved image (e.g., /media/images/abc123.png)
    """
    size = PLATFORM_SPECS.get(platform, "1024x1024")
    full_prompt = f"{image_prompt}{BRAND_STYLE_SUFFIX}"

    response = await client.images.generate(
        model=settings.OPENAI_IMAGE_MODEL,
        prompt=full_prompt[:4000],  # DALL-E 3 prompt limit
        size=size,
        quality="standard",
        n=1,
    )

    image_url = response.data[0].url
    filename = f"{uuid.uuid4().hex}.png"

    if settings.STORAGE_BACKEND == "local":
        return await _save_locally(image_url, filename)
    else:
        return await _upload_to_s3(image_url, filename)


async def _save_locally(url: str, filename: str) -> str:
    """Download image from OpenAI CDN and save locally."""
    media_dir = Path(settings.MEDIA_DIR) / "images"
    media_dir.mkdir(parents=True, exist_ok=True)

    async with httpx.AsyncClient() as http:
        r = await http.get(url, timeout=60)
        r.raise_for_status()
        path = media_dir / filename
        path.write_bytes(r.content)

    return f"/media/images/{filename}"


async def _upload_to_s3(url: str, filename: str) -> str:
    """Phase 2: Upload to S3. Placeholder implementation."""
    raise NotImplementedError("S3 upload coming in Phase 2. Set STORAGE_BACKEND=local for now.")
