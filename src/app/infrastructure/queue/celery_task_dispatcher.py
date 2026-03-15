from app.infrastructure.queue.celery_app import celery_app


class CeleryTaskDispatcher:
    """Отправляет задачи на обработку отчета в Celery."""

    TASK_NAME = "app.infrastructure.tasks.export_report_task.process_export_job"

    def dispatch_export_job(self, job_id: str) -> None:
        """Ставит задачу обработки отчета в брокер сообщений."""

        celery_app.send_task(self.TASK_NAME, args=[job_id])
