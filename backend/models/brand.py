"""Brand profile model."""
import uuid
from sqlalchemy import Column, String, Text, DateTime, func
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from db.session import Base


class BrandProfile(Base):
    __tablename__ = "brand_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_name = Column(String(255), nullable=False, default="Primacy Infotech")
    tagline = Column(Text)
    services = Column(JSONB)           # [{"name": "SEO", "description": "..."}]
    target_audience = Column(Text)
    brand_voice = Column(String(100), default="professional")
    brand_colors = Column(JSONB)       # {"primary": "#hex", "secondary": "#hex"}
    logo_url = Column(Text)
    website_url = Column(String(500))
    keywords = Column(ARRAY(Text))
    competitor_urls = Column(ARRAY(Text))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(500))
    source_type = Column(String(50))   # upload | url | manual
    source_url = Column(Text)
    raw_content = Column(Text)
    chunk_count = Column(String)
    vector_indexed = Column(String, default="false")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
