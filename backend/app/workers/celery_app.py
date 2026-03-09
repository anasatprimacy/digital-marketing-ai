import os
from celery import Celery
from app.config.settings import settings

celery_app = Celery(
    "marketing_workers",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_BROKER_URL
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
)

# Auto-discover tasks in the services
celery_app.autodiscover_tasks([
    'app.services.image_generation_service', 
    'app.workers.publish_tasks',
    'app.workers.orchestration_tasks'
])

from celery.schedules import crontab

celery_app.conf.beat_schedule = {
    'daily-linkedin-orchestration-agent': {
        'task': 'app.workers.orchestration_tasks.run_daily_orchestration',
        'schedule': crontab(hour=8, minute=0), # 8:00 AM UTC Daily
        'args': ('linkedin',)
    },
    'daily-instagram-orchestration-agent': {
        'task': 'app.workers.orchestration_tasks.run_daily_orchestration',
        'schedule': crontab(hour=9, minute=0), # 9:00 AM UTC Daily
        'args': ('instagram',)
    }
}

@celery_app.task
def dummy_health_task():
    return "Celery is operational"
