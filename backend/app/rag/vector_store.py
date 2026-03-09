from langchain_openai import OpenAIEmbeddings
from langchain_postgres.vectorstores import PGVector
from app.config.settings import settings

class VectorStoreManager:
    """Manages connection to PGVector and performs Semantic Searches."""
    
    def __init__(self):
        # Initialize OpenAI Embeddings based on user request
        self.embeddings = OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY
        )
        
        # Connect to Postgres via PGVector Langchain Wrapper
        self.vector_store = PGVector(
            connection=settings.PGVECTOR_CONNECTION_STRING,
            embeddings=self.embeddings,
            collection_name="primacy_knowledge_base",
            use_jsonb=True,
        )

    def add_documents(self, documents: list):
        """Add processed chunks into the PGVector database."""
        self.vector_store.add_documents(documents)

    def similarity_search(self, query: str, k: int = 4) -> list:
        """Retrieve top k most relevant context chunks."""
        results = self.vector_store.similarity_search(query, k=k)
        return results

    def get_retriever(self, k: int = 4):
        """Return the native LangChain retriever interface."""
        return self.vector_store.as_retriever(search_kwargs={"k": k})

vector_store_manager = VectorStoreManager()
