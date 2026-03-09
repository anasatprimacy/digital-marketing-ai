from app.agents.llm import get_ollama_llm
from app.services.knowledge_base_service import knowledge_base_service
from app.agents.prompts import get_prompt_for_platform

class ContentGenerationService:
    @staticmethod
    async def generate_post(theme: str, platform: str) -> str:
        """Core AI Text Generator. Fetches RAG context, constructs platform-specific prompt, invokes local LLM."""
        llm = get_ollama_llm()
        
        # 1. RAG Semantic Retrieval from PGVector
        context_docs = await knowledge_base_service.semantic_search(theme)
        
        if not context_docs:
            context_str = "No specific brand context found for this topic."
        else:
            context_str = "\n---\n".join(context_docs)
            
        # 2. Select Platform Prompt Template
        prompt_template = get_prompt_for_platform(platform)
        
        # 3. Format Prompt (System Injection)
        # Handle the dynamic inputs to the template mapping
        formatted_prompt = prompt_template.format(
            brand_context=context_str,
            theme=theme,
            platform=platform # Used by GENERIC_TEMPLATE if hit
        )
        
        # 4. Inference
        result = llm.invoke(formatted_prompt)
        return result.strip()
