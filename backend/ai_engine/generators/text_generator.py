"""
Text content generator using LangChain + OpenAI GPT-4o.
Retrieves brand context from RAG before generating.
"""
import json
import re
from typing import Optional
from openai import AsyncOpenAI

from core.config import settings
from ai_engine.rag.indexer import retrieve_context
from ai_engine.prompts.templates import build_content_prompt

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def generate_text_content(
    platform: str,
    topic: str,
    brand: dict,
    tone_override: Optional[str] = None,
) -> dict:
    """
    Generate platform-specific marketing content using GPT-4o.

    Args:
        platform: Target platform (linkedin/instagram/facebook/blog)
        topic: Content topic string
        brand: Brand profile dict {company_name, services, brand_voice, ...}
        tone_override: Optional tone override

    Returns:
        dict with keys: title, body, hashtags, cta, image_prompt
    """
    # Step 1: Retrieve brand context from vector store
    rag_context = retrieve_context(query=topic, n_results=4)

    # Step 2: Build prompts
    system_prompt, user_prompt = build_content_prompt(
        platform=platform,
        topic=topic,
        brand=brand,
        rag_context=rag_context,
        tone_override=tone_override,
    )

    # Step 3: Call GPT-4o with JSON mode
    response = await client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.75,
        max_tokens=2000,
    )

    raw = response.choices[0].message.content
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: extract JSON from response
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        result = json.loads(match.group()) if match else {"body": raw}

    return {
        "title": result.get("title"),
        "body": result.get("body", ""),
        "hashtags": result.get("hashtags", []),
        "cta": result.get("cta"),
        "image_prompt": result.get("image_prompt", f"Professional marketing image for {topic}"),
        "platform": platform,
        "generation_model": settings.OPENAI_MODEL,
    }
