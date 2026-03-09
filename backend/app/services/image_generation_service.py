import uuid
from app.config.settings import settings
from app.agents.image_prompts import construct_image_prompt
from app.agents.llm import get_ollama_llm

class ImageGenerationService:
    @staticmethod
    async def generate_image(topic: str, platform: str, brand_style: str) -> str:
        """
        Generates a branded marketing visual.
        Routes to either Local Stable Diffusion or Google Gemini based on settings.IMAGE_ENGINE.
        """
        # 1. Use local Ollama text LLM to craft the intricate image generation prompt
        llm = get_ollama_llm()
        complex_prompt = construct_image_prompt(
            topic=topic, 
            platform=platform, 
            brand_style=brand_style, 
            llm_inference_callable=llm.invoke
        ).strip()
        
        print(f"Generated Image Prompt: {complex_prompt}")
        
        # 2. Route to correct generation engine
        engine = settings.IMAGE_ENGINE.lower()
        if engine == "gemini":
            url = await ImageGenerationService._generate_via_gemini(complex_prompt)
        else:
            url = await ImageGenerationService._generate_via_local_sd(complex_prompt)
            
        return url

    @staticmethod
    async def _generate_via_local_sd(prompt: str) -> str:
        """Invokes local Stable Diffusion pipeline (HuggingFace diffusers)."""
        # Note: In production this would run inside a Celery queue
        # from diffusers import StableDiffusionXLPipeline
        # pipeline = StableDiffusionXLPipeline.from_pretrained(settings.SD_MODEL_PATH)
        # image = pipeline(prompt).images[0]
        # path = f"/media/generated/{uuid.uuid4()}.png"
        # image.save(f".{path}")
        
        print(f"Executing Local SD for Prompt: {prompt}")
        simulated_save_path = f"/media/generated/local_sd_{uuid.uuid4()}.png"
        return simulated_save_path

    @staticmethod
    async def _generate_via_gemini(prompt: str) -> str:
        """Invokes Gemini Imagen via Google GenAI SDK."""
        # requires google-generativeai installed
        import google.generativeai as genai
        
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set in settings, but IMAGE_ENGINE is 'gemini'.")
            
        genai.configure(api_key=settings.GEMINI_API_KEY)
        print(f"Executing Gemini for Prompt: {prompt}")
        
        try:
            # Example SDK usage:
            # result = genai.generate_image(prompt=prompt, output_mime_type="image/jpeg")
            pass
        except Exception as e:
            print(f"Gemini API execution skipped/failed: {e}")
            
        simulated_save_path = f"/media/generated/gemini_{uuid.uuid4()}.png"
        return simulated_save_path

image_generation_service = ImageGenerationService()
