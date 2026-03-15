from pathlib import Path

import aiofiles
from fastapi import UploadFile

from app.infrastructure.config.settings import Settings


class LocalFileStorage:
    CHUNK_SIZE = 1024 * 1024

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def build_upload_path(self, job_id: str, original_filename: str) -> Path:
        suffix = Path(original_filename).suffix
        sanitized_name = Path(original_filename).stem or "upload"
        filename = f"{sanitized_name}_{job_id}{suffix}"
        return self._settings.upload_root / filename

    def build_report_path(self, job_id: str) -> Path:
        return self._settings.report_root / f"report_{job_id}.xlsx"

    async def save_upload(self, source: UploadFile, destination_path: Path) -> None:
        destination_path.parent.mkdir(parents=True, exist_ok=True)
        async with aiofiles.open(destination_path, "wb") as destination_file:
            while chunk := await source.read(self.CHUNK_SIZE):
                await destination_file.write(chunk)
        await source.close()

    @staticmethod
    def exists(path: Path) -> bool:
        return path.exists()
