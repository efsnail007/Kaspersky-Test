from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.api.dependencies import (get_create_export_job_use_case,
                                  get_export_job_result_use_case,
                                  get_export_job_status_use_case)
from app.api.schemas.export import ExportJobResponse
from app.application.use_cases.create_export_job import CreateExportJobUseCase
from app.application.use_cases.get_export_job_result import \
    GetExportJobResultUseCase
from app.application.use_cases.get_export_job_status import \
    GetExportJobStatusUseCase

router = APIRouter(prefix="/public/report", tags=["report"])


@router.post("/export", response_model=ExportJobResponse, status_code=202)
async def create_export_job(
    file: UploadFile = File(...),
    use_case: CreateExportJobUseCase = Depends(get_create_export_job_use_case),
) -> ExportJobResponse:
    """Создает новое задание на построение отчета по загруженному файлу."""

    if file.filename is None:
        raise HTTPException(status_code=400, detail="Uploaded file must have a name")

    try:
        job = await use_case.execute(source=file, source_file_name=file.filename)
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file must be a valid UTF-8 text file",
        ) from exc
    return ExportJobResponse.from_dto(job)


@router.get("/export/{job_id}", response_model=ExportJobResponse)
async def get_export_job_status(
    job_id: str,
    use_case: GetExportJobStatusUseCase = Depends(get_export_job_status_use_case),
) -> ExportJobResponse:
    """Возвращает статус ранее созданного задания."""

    job = await use_case.execute(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Export job was not found")
    return ExportJobResponse.from_dto(job)


@router.get("/export/{job_id}/download")
async def download_export_job_result(
    job_id: str,
    use_case: GetExportJobResultUseCase = Depends(get_export_job_result_use_case),
) -> FileResponse:
    """Отдает готовый XLSX-файл, если обработка уже завершена."""

    result_path = await use_case.execute(job_id)
    if result_path is None:
        raise HTTPException(status_code=404, detail="Export result is not ready")
    return FileResponse(
        path=result_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=result_path.name,
    )
