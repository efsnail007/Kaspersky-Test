import asyncio

from app.application.use_cases.process_report_file import \
    ProcessReportFileUseCase
from app.domain.enums.export_job_status import ExportJobStatus
from app.domain.services.frequency_aggregator import FrequencyAggregator
from app.infrastructure.db.repositories.postgres_job_repository import \
    PostgresJobRepository
from app.infrastructure.db.session import SessionLocal
from app.infrastructure.morphology.pymorphy_word_normalizer import \
    PymorphyWordNormalizer
from app.infrastructure.queue.celery_app import celery_app
from app.infrastructure.reports.openpyxl_report_writer import \
    OpenpyxlReportWriter


@celery_app.task(name="app.infrastructure.tasks.export_report_task.process_export_job")
def process_export_job(job_id: str) -> None:
    asyncio.run(_process_export_job(job_id))


async def _process_export_job(job_id: str) -> None:
    async with SessionLocal() as session:
        repository = PostgresJobRepository(session)

        try:
            job = await repository.get(job_id)
            if job is None:
                raise KeyError(f"Export job {job_id} was not found")

            await repository.update_status(job_id, ExportJobStatus.PROCESSING)

            use_case = ProcessReportFileUseCase(
                aggregator=FrequencyAggregator(
                    word_normalizer=PymorphyWordNormalizer()
                ),
                report_writer=OpenpyxlReportWriter(),
            )
            use_case.execute(
                source_path=job.source_file_path,
                destination_path=job.result_file_path,
            )
            await repository.update_status(job_id, ExportJobStatus.DONE)
        except Exception as exc:
            await repository.update_status(
                job_id,
                ExportJobStatus.FAILED,
                error_message=str(exc),
            )
            raise
