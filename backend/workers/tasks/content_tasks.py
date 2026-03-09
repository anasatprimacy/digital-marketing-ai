"""
Celery tasks for content generation and trend refresh.
These run asynchronously via Celery workers.
"""
import asyncio
from workers.celery_app import celery_app


@celery_app.task(name="workers.tasks.content_tasks.generate_content_batch", bind=True, max_retries=3)
def generate_content_batch(
    self,
    topic_id: str | None,
    topic_text: str | None,
    platforms: list[str],
    generate_image: bool = True,
    tone_override: str | None = None,
    user_id: str | None = None,
):
    """
    Generate marketing content for multiple platforms.
    Runs inside Celery worker — uses asyncio.run() to call async AI functions.
    """
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            _async_generate_content_batch(
                topic_id=topic_id,
                topic_text=topic_text,
                platforms=platforms,
                generate_image=generate_image,
                tone_override=tone_override,
                user_id=user_id,
            )
        )
        return result
    except Exception as exc:
        self.retry(exc=exc, countdown=30)
    finally:
        loop.close()


async def _async_generate_content_batch(
    topic_id, topic_text, platforms, generate_image, tone_override, user_id
):
    from db.session import AsyncSessionLocal
    from models.content import ContentPiece, ContentTopic
    from models.brand import BrandProfile
    from ai_engine.generators.text_generator import generate_text_content
    from ai_engine.generators.image_generator import generate_image as gen_img
    from sqlalchemy import select

    async with AsyncSessionLocal() as db:
        # Load brand profile
        brand_result = await db.execute(select(BrandProfile).limit(1))
        brand = brand_result.scalar_one_or_none()
        brand_dict = {
            "company_name": brand.company_name if brand else "Primacy Infotech",
            "services": str(brand.services) if brand else "IT services",
            "brand_voice": brand.brand_voice if brand else "professional",
            "target_audience": brand.target_audience if brand else "businesses",
        }

        # Resolve topic text
        topic = topic_text
        if not topic and topic_id:
            topic_result = await db.execute(select(ContentTopic).where(ContentTopic.id == topic_id))
            topic_obj = topic_result.scalar_one_or_none()
            topic = topic_obj.title if topic_obj else "Digital Marketing Trends"

        generated_ids = []
        for platform in platforms:
            # Generate text content
            content_data = await generate_text_content(
                platform=platform,
                topic=topic,
                brand=brand_dict,
                tone_override=tone_override,
            )

            # Generate image if requested
            image_url = None
            if generate_image and content_data.get("image_prompt"):
                try:
                    image_url = await gen_img(content_data["image_prompt"], platform=platform)
                except Exception as e:
                    print(f"[IMAGE] Generation failed for {platform}: {e}")

            # Save content piece to DB
            piece = ContentPiece(
                topic_id=topic_id,
                platform=platform,
                title=content_data.get("title"),
                body=content_data.get("body", ""),
                hashtags=content_data.get("hashtags", []),
                cta=content_data.get("cta"),
                image_url=image_url,
                image_prompt=content_data.get("image_prompt"),
                status="pending",
                generation_model=content_data.get("generation_model"),
                created_by=user_id,
            )
            db.add(piece)
            await db.commit()
            await db.refresh(piece)
            generated_ids.append(str(piece.id))

        return {"generated": generated_ids}


@celery_app.task(name="workers.tasks.content_tasks.refresh_trends")
def refresh_trends():
    """Daily task: scrape trends and save as ContentTopics in DB."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(_async_refresh_trends())
    finally:
        loop.close()


async def _async_refresh_trends():
    from ai_engine.trends.trend_detector import detect_trends
    from db.session import AsyncSessionLocal
    from models.content import ContentTopic
    from models.brand import BrandProfile
    from sqlalchemy import select

    async with AsyncSessionLocal() as db:
        brand_result = await db.execute(select(BrandProfile).limit(1))
        brand = brand_result.scalar_one_or_none()
        brand_profile_str = f"{brand.company_name}: {brand.services}" if brand else "IT services company"

    topics = detect_trends(brand_profile=brand_profile_str)

    async with AsyncSessionLocal() as db:
        for t in topics:
            topic = ContentTopic(
                title=t.get("title", ""),
                description=t.get("description", ""),
                source="ai_trend",
                relevance_score=t.get("relevance_score", 0.5),
            )
            db.add(topic)
        await db.commit()

    print(f"[TRENDS] Saved {len(topics)} topics")


@celery_app.task(name="workers.tasks.content_tasks.scrape_competitors")
def scrape_competitors():
    """Weekly task: scrape competitor content summaries."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(_async_scrape_competitors())
    finally:
        loop.close()


async def _async_scrape_competitors():
    from db.session import AsyncSessionLocal
    from models.brand import BrandProfile
    from models.trend import CompetitorSnapshot
    from sqlalchemy import select
    import httpx
    from bs4 import BeautifulSoup

    async with AsyncSessionLocal() as db:
        brand_result = await db.execute(select(BrandProfile).limit(1))
        brand = brand_result.scalar_one_or_none()
        urls = brand.competitor_urls if brand and brand.competitor_urls else []

    for url in urls[:5]:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                r = await client.get(url)
                soup = BeautifulSoup(r.text, "html.parser")
                title = soup.title.string if soup.title else url
                paragraphs = " ".join(p.get_text(strip=True) for p in soup.find_all("p")[:5])
                summary = paragraphs[:500]

            async with AsyncSessionLocal() as db:
                snap = CompetitorSnapshot(
                    competitor_name=url.split("/")[2],
                    platform="web",
                    post_url=url,
                    content_summary=summary,
                    engagement_score=0.5,
                )
                db.add(snap)
                await db.commit()
        except Exception as e:
            print(f"[COMPETITORS] Error scraping {url}: {e}")
