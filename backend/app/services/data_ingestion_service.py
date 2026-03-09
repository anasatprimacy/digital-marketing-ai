from app.rag.document_loaders import knowledge_loader
from app.rag.text_splitter import chunking_service
from app.rag.vector_store import vector_store_manager

class DataIngestionService:
    @staticmethod
    async def fetch_website_content(url: str) -> str:
        """Fetch text from website HTML and inject into Knowledge Base."""
        docs = knowledge_loader.load_website(url)
        chunks = chunking_service.split_documents(docs)
        vector_store_manager.add_documents(chunks)
        return f"Scraped and vectorized {len(chunks)} chunks from {url}"

    @staticmethod
    async def fetch_social_metrics(platform: str, account_id: str) -> dict:
        """Fetch recent post performance to feed back to the DB."""
        # Future implementation using API tokens
        return {"likes": 120, "comments": 15, "shares": 5, "platform": platform}
        
    @staticmethod
    async def ingest_raw_text(text: str, source: str) -> str:
        """Process and vectorize raw text (e.g., brand guidelines)."""
        docs = knowledge_loader.load_text_content(text, source)
        chunks = chunking_service.split_documents(docs)
        vector_store_manager.add_documents(chunks)
        return f"Vectorized {len(chunks)} chunks from {source}"
