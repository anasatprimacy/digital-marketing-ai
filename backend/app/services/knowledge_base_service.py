from app.agents.llm import get_ollama_llm
from app.rag.vector_store import vector_store_manager
from app.rag.document_loaders import knowledge_loader
from app.rag.text_splitter import chunking_service

class KnowledgeBaseService:
    """Manages Vector Database interactions for Semantic Search."""
    
    @staticmethod
    async def store_document(text: str, metadata: dict):
        """Chunk text, create embeddings, store in Vector DB."""
        docs = knowledge_loader.load_text_content(text, metadata.get("source", "manual_entry"))
        chunks = chunking_service.split_documents(docs)
        vector_store_manager.add_documents(chunks)
        return {"status": "stored", "chunks": len(chunks)}

    @staticmethod
    async def semantic_search(query: str, top_k: int = 4) -> list:
        """Retrieve most relevant context from PGVector for the LLM."""
        results = vector_store_manager.similarity_search(query, k=top_k)
        # Extract just the raw text content for prompt injection
        return [doc.page_content for doc in results]
