import codecs
from pathlib import Path

import aiofiles

from app.domain.ports.binary_file import BinaryFile
from app.infrastructure.config.settings import Settings


class LocalFileStorage:
    """Сохраняет входные и выходные файлы на локальный диск."""

    CHUNK_SIZE = 1024 * 1024

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def build_upload_path(self, job_id: str, original_filename: str) -> Path:
        """Строит путь для сохранения загруженного пользователем файла."""

        suffix = Path(original_filename).suffix
        sanitized_name = Path(original_filename).stem or "upload"
        filename = f"{sanitized_name}_{job_id}{suffix}"
        return self._settings.upload_root / filename

    def build_report_path(self, job_id: str) -> Path:
        """Строит путь для итогового файла отчета."""

        return self._settings.report_root / f"report_{job_id}.xlsx"

    async def save_upload(self, source: BinaryFile, destination_path: Path) -> None:
        """Потоково сохраняет UTF-8 текстовый файл на диск."""

        destination_path.parent.mkdir(parents=True, exist_ok=True)
        decoder = codecs.getincrementaldecoder("utf-8")(errors="strict")

        try:
            async with aiofiles.open(destination_path, "wb") as destination_file:
                while chunk := await source.read(self.CHUNK_SIZE):
                    decoder.decode(chunk)
                    await destination_file.write(chunk)
                decoder.decode(b"", final=True)
        except UnicodeDecodeError:
            self.remove(destination_path)
            raise
        finally:
            await source.close()

    @staticmethod
    def exists(path: Path) -> bool:
        """Проверяет существование файла по указанному пути."""

        return path.exists()

    @staticmethod
    def remove(path: Path) -> None:
        """Удаляет файл, если он был создан ранее."""

        path.unlink(missing_ok=True)
