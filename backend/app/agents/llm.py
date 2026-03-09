from langchain_community.llms import Ollama
from app.config.settings import settings

def get_ollama_llm(temperature: float = 0.7) -> Ollama:
    """Returns a LangChain Ollama LLM wrapper instance configured for the system."""
    return Ollama(
        base_url=settings.OLLAMA_BASE_URL,
        model=settings.OLLAMA_MODEL,
        temperature=temperature
    )
