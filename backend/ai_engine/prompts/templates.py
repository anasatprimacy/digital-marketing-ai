"""
Prompt templates for each platform.
Returns formatted system + user prompt strings.
"""

PLATFORM_CONFIGS = {
    "linkedin": {
        "tone": "professional, insightful, thought-leadership",
        "max_words": 300,
        "format": "structured paragraphs with line breaks, 3-5 hashtags",
        "cta": "encourage connection, comment, or share",
    },
    "instagram": {
        "tone": "casual, vibrant, aspirational, emoji-friendly",
        "max_words": 150,
        "format": "short punchy copy, 15-20 hashtags, emojis",
        "cta": "save this, follow, DM us",
    },
    "facebook": {
        "tone": "community-focused, conversational, helpful",
        "max_words": 200,
        "format": "1-2 paragraphs, 3-5 hashtags, question to spark engagement",
        "cta": "comment your thoughts, share with a friend",
    },
    "blog": {
        "tone": "authoritative, SEO-optimized, educational",
        "max_words": 1200,
        "format": "H1 title, intro, 4-6 H2 sections, conclusion, meta description",
        "cta": "read more, contact us, free consultation",
    },
}

CONTENT_SYSTEM_PROMPT = """You are an expert digital marketing content strategist for {company_name}.

Company: {company_name}
Services: {services}
Target Audience: {target_audience}
Brand Voice: {brand_voice}

Brand Context from Knowledge Base:
{rag_context}

IMPORTANT RULES:
- Always align content with the company's brand voice
- Never make false claims
- Focus on value to the reader
- Content must be original and authentic
"""

CONTENT_USER_PROMPT = """Create a {platform} post about this topic:

Topic: {topic}

Platform Requirements:
- Tone: {tone}
- Max words: {max_words}
- Format: {format}
- CTA style: {cta}
{tone_override_instruction}

Return a JSON object with these exact keys:
{{
  "title": "Post title or headline (null for Instagram/Facebook)",
  "body": "Main post content",
  "hashtags": ["list", "of", "hashtags"],
  "cta": "Call to action text",
  "image_prompt": "Detailed visual prompt for DALL-E image generation describing a professional marketing image"
}}
"""

TREND_ANALYSIS_PROMPT = """You are a digital marketing trend analyst specializing in the IT and software industry in India.

Given these trending topics from the internet:
{raw_trends}

And this company profile:
{company_profile}

Select and refine the top 10 most relevant content topics for this company's marketing.
For each topic, provide:
- A compelling, specific blog/post title
- Why it's relevant (1 sentence)
- Relevance score (0.0 to 1.0)

Return as JSON array:
[{{"title": "...", "description": "...", "relevance_score": 0.0}}]
"""


def build_content_prompt(
    platform: str,
    topic: str,
    brand: dict,
    rag_context: str,
    tone_override: str | None = None,
) -> tuple[str, str]:
    config = PLATFORM_CONFIGS.get(platform, PLATFORM_CONFIGS["linkedin"])
    tone_instr = f"\n- IMPORTANT: Use a {tone_override} tone override." if tone_override else ""

    system = CONTENT_SYSTEM_PROMPT.format(
        company_name=brand.get("company_name", "Primacy Infotech"),
        services=brand.get("services", "IT services, digital marketing, web development"),
        target_audience=brand.get("target_audience", "businesses looking for digital transformation"),
        brand_voice=brand.get("brand_voice", "professional"),
        rag_context=rag_context or "No additional context available.",
    )
    user = CONTENT_USER_PROMPT.format(
        platform=platform,
        topic=topic,
        tone=config["tone"],
        max_words=config["max_words"],
        format=config["format"],
        cta=config["cta"],
        tone_override_instruction=tone_instr,
    )
    return system, user
