from langchain_core.prompts import PromptTemplate

# Template to build the ultimate descriptive visual prompt for SD / Gemini
IMAGE_PROMPT_CONSTRUCTOR = PromptTemplate.from_template(
    """
Create a highly detailed, descriptive image generation prompt.

Subject Topic: {topic}
Target Platform/Format: {platform}
Brand Aesthetic: {brand_style}

Crucial Requirements:
1. It MUST maintain Primacy's corporate colors (Electric blue, minimalist white accents, sleek greys).
2. It MUST have a modern tech aesthetic (sharp vectors, glassmorphism, or high-end photography).
3. If it is a 'linkedin_banner', it must be wide landscape formatted visually.
4. Ensure the output is JUST the prompt string, 1 paragraph maximum, ready to pass into a Diffusion model. DO NOT include any introductory or concluding text.

Example output: A wide modern corporate banner of a glowing AI neural network overlaying an electric blue and minimalist white background, professional marketing typography space, high resolution 8k.
"""
)

def construct_image_prompt(topic: str, platform: str, brand_style: str, llm_inference_callable) -> str:
    """Use an LLM to generate the final heavy visual description string."""
    formatted = IMAGE_PROMPT_CONSTRUCTOR.format(topic=topic, platform=platform, brand_style=brand_style)
    # Invoke the text LLM to craft the image prompt
    return llm_inference_callable(formatted)
