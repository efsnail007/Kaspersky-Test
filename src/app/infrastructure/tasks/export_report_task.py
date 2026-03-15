import asyncio

from app.containers import build_process_report_file_use_case
from app.domain.enums.export_job_status import ExportJobStatus
from app.infrastructure.db.repositories.postgres_job_repository import \
    PostgresJobRepository
from app.infrastructure.db.session import SessionLocal
from app.infrastructure.queue.celery_app import celery_app


@celery_app.task(name="app.infrastructure.tasks.export_report_task.process_export_job")
def process_export_job(job_id: str) -> None:
    """Точка входа Celery для обработки задания на экспорт."""

    asyncio.run(_process_export_job(job_id))


async def _process_export_job(job_id: str) -> None:
    """Выполняет обработку файла и обновляет статусы задания."""

    async with SessionLocal() as session:
        repository = PostgresJobRepository(session)
        job_exists = False

        try:
            job = await repository.get(job_id)
            if job is None:
                raise KeyError(f"Export job {job_id} was not found")
            job_exists = True

            await repository.update_status(job_id, ExportJobStatus.PROCESSING)

            use_case = build_process_report_file_use_case()
            result = use_case.execute(
                source_path=job.source_file_path,
                destination_path=job.result_file_path,
            )
            await repository.update_status(
                job_id,
                ExportJobStatus.DONE,
                result_file_path=result.destination_path,
            )
        except Exception as exc:
            if job_exists:
                await repository.update_status(
                    job_id,
                    ExportJobStatus.FAILED,
                    error_message=str(exc),
                )
            raise
