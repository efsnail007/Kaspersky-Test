from pathlib import Path
from typing import Protocol

from app.domain.ports.binary_file import BinaryFile


class FileStorage(Protocol):
    """Контракт хранилища исходных и результирующих файлов."""

    def build_upload_path(self, job_id: str, original_filename: str) -> Path: ...

    def build_report_path(self, job_id: str) -> Path: ...

    async def save_upload(self, source: BinaryFile, destination_path: Path) -> None: ...

    def exists(self, path: Path) -> bool: ...

    def remove(self, path: Path) -> None: ...
