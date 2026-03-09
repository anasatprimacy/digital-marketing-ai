import asyncio
import os
import sys

# Add backend to path so imports work correctly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.content_generation_service import content_generation_service
from app.services.data_ingestion_service import data_ingestion_service

async def test_prompt_generation():
    print("--- Ingesting Mock Brand Context ---")
    mock_brand_text = (
        "Primacy Infotech is an AI automation and digital marketing agency. "
        "Our core services include building Custom AI Agents, managing LinkedIn Social Media accounts natively using LLMs, "
        "and performing Competitor Analysis on Instagram. "
    )
    
    try:
        await data_ingestion_service.ingest_raw_text(
            text=mock_brand_text, 
            source="mock_test_guidelines_prompts"
        )
        
        theme = "How Custom AI Agents map to Marketing Success"
        platforms = ["linkedin", "instagram", "facebook", "blog"]
        
        for platform in platforms:
            print(f"\n======================================")
            print(f"GENERATING FOR: {platform.upper()}")
            print(f"======================================")
            
            # We use a mock LLM or rely on Ollama if it's running
            # Note: For strict testing, this requires Ollama running with the llama3 model.
            try:
                result = await content_generation_service.generate_post(theme=theme, platform=platform)
                print(f"\n{result}\n")
                word_count = len(result.split())
                print(f"Word Count: {word_count}")
            except Exception as inner_e:
                print(f"Failed to generate for {platform}: {inner_e}")
                
    except Exception as e:
        print(f"Test Setup Failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_prompt_generation())
