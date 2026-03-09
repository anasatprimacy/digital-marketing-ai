"""
Celery application configuration.
Uses Redis as broker and result backend.
Includes periodic task schedule (beat).
"""
from celery import Celery
from celery.schedules import crontab

from core.config import settings

celery_app = Celery(
    "primacy_marketing",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "workers.tasks.content_tasks",
        "workers.tasks.publish_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_routes={
        "workers.tasks.content_tasks.*": {"queue": "content"},
        "workers.tasks.publish_tasks.*": {"queue": "publish"},
    },
)

# ── Periodic Tasks (Celery Beat) ─────────────────────────────
celery_app.conf.beat_schedule = {
    # Refresh trending topics every day at 6 AM IST
    "refresh-trends-daily": {
        "task": "workers.tasks.content_tasks.refresh_trends",
        "schedule": crontab(hour=6, minute=0),
    },
    # Scrape competitors every Monday at 7 AM IST
    "scrape-competitors-weekly": {
        "task": "workers.tasks.content_tasks.scrape_competitors",
        "schedule": crontab(hour=7, minute=0, day_of_week="monday"),
    },
}
