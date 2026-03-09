import asyncio
import os
import sys

# Add backend to path so imports work correctly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.data_ingestion_service import data_ingestion_service
from app.services.knowledge_base_service import knowledge_base_service

async def test_rag_pipeline():
    print("--- Testing Data Ingestion ---")
    mock_brand_text = (
        "Primacy Infotech is an AI automation and digital marketing agency. "
        "Our core services include building Custom AI Agents, managing LinkedIn Social Media accounts natively using LLMs, "
        "and performing Competitor Analysis on Instagram. "
        "When writing for LinkedIn, our tone should be professional, insightful, and slightly authoritative. "
        "We never use excessive emojis."
    )
    
    try:
        print("Ingesting mock text...")
        ingest_result = await data_ingestion_service.ingest_raw_text(
            text=mock_brand_text, 
            source="mock_test_guidelines"
        )
        print(f"Ingest Result: {ingest_result}")
        
        print("\n--- Testing Retrieval 1 ---")
        q1 = "What type of services does Primacy offer?"
        retrieval_1 = await knowledge_base_service.semantic_search(q1)
        print(f"Query: {q1}")
        print(f"Retrieved Context:\n{retrieval_1}")

        print("\n--- Testing Retrieval 2 ---")
        q2 = "What tone should Primacy use in LinkedIn posts?"
        retrieval_2 = await knowledge_base_service.semantic_search(q2)
        print(f"Query: {q2}")
        print(f"Retrieved Context:\n{retrieval_2}")

    except Exception as e:
        print(f"Test Failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_rag_pipeline())
