from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "cypher_jobs",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks"],
)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Africa/Gaborone",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "source-scan-dispatch": {
            "task": "app.workers.tasks.dispatch_enabled_source_scans",
            "schedule": 300.0,
        }
    },
)
