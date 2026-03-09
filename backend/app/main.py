from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.db.session import engine, Base
from app.api.routers import router as core_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup/shutdown tasks."""
    # Create DB tables on startup (For dev. Use Alembic in prod)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown tasks (close celery/redis pools if needed)

app = FastAPI(
    title=settings.APP_NAME,
    description="Agentic Marketing Backend using Modular Architecture",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # Set in .env, e.g. "https://app.primacy.com,http://localhost:3000"
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)

# Include the main router under v1
app.include_router(core_router, prefix="/api/v1")

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": "2.0.0"}
