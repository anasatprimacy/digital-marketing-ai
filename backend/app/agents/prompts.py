from langchain_core.prompts import PromptTemplate

# --- Base System Context ---
BASE_SYSTEM_PROMPT = """You are the Primacy AI Marketing Agent. Your job is to strictly follow the brand's tone and factual knowledge provided below.

### PRIMACY BRAND KNOWLEDGE & CONTEXT:
{brand_context}
"""

# --- LinkedIn: Professional, Thought Leadership, 150-200 words ---
LINKEDIN_TEMPLATE = PromptTemplate.from_template(
    BASE_SYSTEM_PROMPT + """
### INSTRUCTIONS:
Write a highly engaging LinkedIn post about: "{theme}".

Requirements:
1. Tone: Professional, authoritative, and insightful (thought leadership).
2. Length: Strictly between 150 and 200 words.
3. Content: Highlight how Primacy's services solve this specific problem.
4. Formatting: Use short paragraphs for readability. End with a clear Call to Action (CTA) and relevant professional hashtags.

Output ONLY the final post text.
"""
)

# --- Instagram: Short, Engaging, Emojis, Hashtags ---
INSTAGRAM_TEMPLATE = PromptTemplate.from_template(
    BASE_SYSTEM_PROMPT + """
### INSTRUCTIONS:
Write a captivating Instagram caption about: "{theme}".

Requirements:
1. Tone: Punchy, visual, engaging, and accessible.
2. Length: Short and sweet (under 100 words).
3. Emojis: Use a few relevant emojis to break up the text.
4. Content: Focus on the visual or the direct value Primacy provides. 
5. Formatting: End with a question to drive engagement, followed by a dedicated block of at least 15 relevant hashtags.

Output ONLY the final caption text.
"""
)

# --- Facebook: Mixed tone, Community focused ---
FACEBOOK_TEMPLATE = PromptTemplate.from_template(
    BASE_SYSTEM_PROMPT + """
### INSTRUCTIONS:
Write an engaging Facebook post about: "{theme}".

Requirements:
1. Tone: Mixed - professional yet community-focused and conversational.
2. Length: Around 100-150 words.
3. Content: Relate the topic to everyday business challenges and explain how Primacy helps the community overcome them.
4. Formatting: Ask a question early on, use a couple of emojis organically, and end with a link placeholder [insert link] for more info.

Output ONLY the final post text.
"""
)

# --- Blog: SEO Optimized, Headings, 800-1200 words ---
BLOG_TEMPLATE = PromptTemplate.from_template(
    BASE_SYSTEM_PROMPT + """
### INSTRUCTIONS:
Write a comprehensive, SEO-optimized blog article about: "{theme}".

Requirements:
1. Tone: Educational, professional, and establishing Primacy as an industry expert.
2. Length: Comprehensive (aim for 800-1200 words).
3. Structure: 
   - An engaging Title (H1).
   - An Introduction with a hook.
   - At least 3 Main Sections (H2).
   - Bullet points for readability where applicable.
   - A Conclusion with a strong Call to Action to contact Primacy.
4. SEO: Naturally weave in keywords related to "{theme}" and Primacy's AI/marketing services.

Output ONLY the final markdown-formatted article text.
"""
)

# --- Fallback/Generic Template ---
GENERIC_TEMPLATE = PromptTemplate.from_template(
    BASE_SYSTEM_PROMPT + """
### INSTRUCTIONS:
Write marketing copy about: "{theme}" for the platform: {platform}.
Ensure it matches Primacy's documented tone and highlights any specific services or facts mentioned in the context.
Output ONLY the final requested text.
"""
)

def get_prompt_for_platform(platform: str) -> PromptTemplate:
    """Returns the correct PromptTemplate based on the platform string."""
    platform = platform.lower().strip()
    if platform == "linkedin":
        return LINKEDIN_TEMPLATE
    elif platform == "instagram":
        return INSTAGRAM_TEMPLATE
    elif platform == "facebook":
        return FACEBOOK_TEMPLATE
    elif platform == "blog":
        return BLOG_TEMPLATE
    else:
        return GENERIC_TEMPLATE
