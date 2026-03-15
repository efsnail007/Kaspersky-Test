from pathlib import Path
from typing import Protocol

from fastapi import UploadFile


class FileStorage(Protocol):
    def build_upload_path(self, job_id: str, original_filename: str) -> Path: ...

    def build_report_path(self, job_id: str) -> Path: ...

    async def save_upload(self, source: UploadFile, destination_path: Path) -> None: ...

    def exists(self, path: Path) -> bool: ...
