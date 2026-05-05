from celery import Celery
from app.core.config import settings

celery_app = Celery("cemetery", broker=settings.redis_url)
celery_app.conf.update(
    task_track_started=True,
    task_always_eager=settings.celery_task_always_eager,
    task_store_eager_result=settings.celery_task_store_eager_result,
    task_ignore_result=True,
    timezone="Europe/Moscow",
)
