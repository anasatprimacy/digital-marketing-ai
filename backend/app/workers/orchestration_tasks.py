import asyncio
from app.workers.celery_app import celery_app
from app.agents.orchestrator import orchestration_agent

async def _run_async_pipeline(platform: str):
    """Async IO wrapper to handle the Orchestrator execution."""
    return await orchestration_agent.execute_daily_pipeline(platform=platform)

@celery_app.task(name="app.workers.orchestration_tasks.run_daily_orchestration")
def run_daily_orchestration(platform: str = "linkedin"):
    """
    Celery background worker task for running the entire master orchestration pipeline.
    Invoked daily by Celery Beat.
    """
    import logging
    logging.info(f"Starting scheduled Orchestration Pipeline for Platform: {platform}")
    return asyncio.run(_run_async_pipeline(platform))
