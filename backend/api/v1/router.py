"""Main API v1 router — registers all sub-routers."""
from fastapi import APIRouter

from api.v1.auth import router as auth_router
from api.v1.topics import router as topics_router
from api.v1.content import router as content_router
from api.v1.approval import router as approval_router
from api.v1.schedule import router as schedule_router, publish_router
from api.v1.brand import router as brand_router
from api.v1.analytics import router as analytics_router
from api.v1.settings import router as settings_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(brand_router)
api_router.include_router(topics_router)
api_router.include_router(content_router)
api_router.include_router(approval_router)
api_router.include_router(schedule_router)
api_router.include_router(publish_router)
api_router.include_router(analytics_router)
api_router.include_router(settings_router)
