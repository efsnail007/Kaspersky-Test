from celery import Celery

from app.infrastructure.config.settings import get_settings

settings = get_settings()
celery_app = Celery(
    "kaspersky_test",
    broker=settings.broker_url,
    include=["app.infrastructure.tasks.export_report_task"],
)
celery_app.conf.task_default_queue = "export_jobs"
