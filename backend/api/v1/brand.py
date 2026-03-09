"""Brand profile API routes."""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import List, Optional

from db.session import get_db
from models.brand import BrandProfile, KnowledgeDocument
from models.user import User
from core.deps import get_current_user

router = APIRouter(prefix="/brand", tags=["Brand"])


class BrandProfileUpdate(BaseModel):
    company_name: Optional[str] = None
    tagline: Optional[str] = None
    services: Optional[list] = None
    target_audience: Optional[str] = None
    brand_voice: Optional[str] = None
    brand_colors: Optional[dict] = None
    website_url: Optional[str] = None
    keywords: Optional[List[str]] = None
    competitor_urls: Optional[List[str]] = None


@router.get("/profile")
async def get_brand_profile(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(BrandProfile).limit(1))
    profile = result.scalar_one_or_none()
    if not profile:
        # Create default
        profile = BrandProfile(company_name="Primacy Infotech", brand_voice="professional")
        db.add(profile)
        await db.commit()
        await db.refresh(profile)
    return profile


@router.put("/profile")
async def update_brand_profile(
    payload: BrandProfileUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(BrandProfile).limit(1))
    profile = result.scalar_one_or_none()
    if not profile:
        profile = BrandProfile()
        db.add(profile)
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(profile, field, value)
    await db.commit()
    await db.refresh(profile)
    return profile


@router.post("/documents")
async def upload_knowledge_document(
    title: str,
    source_type: str = "upload",
    content: str = "",
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Upload a text document to the RAG knowledge base."""
    from ai_engine.rag.indexer import index_document

    doc = KnowledgeDocument(title=title, source_type=source_type, raw_content=content)
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    # Index to vector store asynchronously
    await index_document(str(doc.id), title, content)

    doc.vector_indexed = "true"
    await db.commit()
    return {"message": "Document uploaded and indexed", "document_id": str(doc.id)}


@router.get("/documents")
async def list_documents(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(KnowledgeDocument))
    return result.scalars().all()
