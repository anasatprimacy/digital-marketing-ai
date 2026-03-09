"""
RAG Document Indexer — embeds text chunks into ChromaDB vector store.
Uses OpenAI text-embedding-ada-002 for embeddings.
"""
import chromadb
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from core.config import settings

# ChromaDB client (HTTP mode for Docker container)
chroma_client = chromadb.HttpClient(host=settings.CHROMA_HOST, port=settings.CHROMA_PORT)
embeddings = OpenAIEmbeddings(
    model=settings.OPENAI_EMBEDDING_MODEL,
    openai_api_key=settings.OPENAI_API_KEY,
)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100,
    separators=["\n\n", "\n", ". ", " "],
)


def get_collection():
    return chroma_client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )


async def index_document(doc_id: str, title: str, content: str) -> int:
    """Split, embed, and store document chunks. Returns chunk count."""
    collection = get_collection()
    chunks = text_splitter.split_text(content)

    if not chunks:
        return 0

    chunk_embeddings = embeddings.embed_documents(chunks)

    ids = [f"{doc_id}__chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"doc_id": doc_id, "title": title, "chunk": i} for i in range(len(chunks))]

    collection.add(
        ids=ids,
        embeddings=chunk_embeddings,
        documents=chunks,
        metadatas=metadatas,
    )
    return len(chunks)


def retrieve_context(query: str, n_results: int = 5) -> str:
    """Retrieve top-N relevant chunks for a query."""
    collection = get_collection()
    query_embedding = embeddings.embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas"],
    )
    docs = results.get("documents", [[]])[0]
    return "\n\n---\n\n".join(docs) if docs else ""
