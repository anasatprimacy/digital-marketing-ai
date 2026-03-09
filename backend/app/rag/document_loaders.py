from langchain_community.document_loaders import WebBaseLoader, TextLoader
from langchain_core.documents import Document

class KnowledgeLoader:
    """Handles extracting data from various Primacy sources."""
    
    @staticmethod
    def load_website(url: str) -> list[Document]:
        """Scrape and load web pages (e.g., Primacy site or case studies)."""
        loader = WebBaseLoader(url)
        return loader.load()

    @staticmethod
    def load_text_content(text: str, source_metadata: str) -> list[Document]:
        """Load direct raw text (e.g., past social post descriptions)."""
        doc = Document(page_content=text, metadata={"source": source_metadata})
        return [doc]

    @staticmethod
    def load_image_context(image_description: str, image_url: str) -> list[Document]:
        """Convert a textual description of a marketing image into search context."""
        doc = Document(
            page_content=f"Marketing Image Content: {image_description}", 
            metadata={"source": "marketing_image", "url": image_url}
        )
        return [doc]

knowledge_loader = KnowledgeLoader()
