from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "measurements",
    broker=settings.resolved_celery_broker_url,
    backend=settings.resolved_celery_result_backend,
    include=["app.tasks.analytics"],
)

celery_app.conf.update(
    accept_content=["json"],
    enable_utc=True,
    result_expires=settings.task_result_ttl_seconds,
    result_serializer="json",
    task_serializer="json",
    task_track_started=True,
    timezone="UTC",
)
