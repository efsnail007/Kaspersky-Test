import asyncio
from pathlib import Path

import pytest

from app.infrastructure.config.settings import Settings
from app.infrastructure.storage.local_file_storage import LocalFileStorage


class StubBinaryFile:
    def __init__(self, chunks: list[bytes]) -> None:
        self._chunks = chunks
        self._index = 0
        self.closed = False

    async def read(self, size: int = -1) -> bytes:
        if self._index >= len(self._chunks):
            return b""
        chunk = self._chunks[self._index]
        self._index += 1
        return chunk

    async def seek(self, offset: int) -> int:
        self._index = offset
        return self._index

    async def close(self) -> None:
        self.closed = True


def _build_settings(tmp_path: Path) -> Settings:
    return Settings(
        app_host="127.0.0.1",
        app_port=8000,
        postgres_host="localhost",
        postgres_port=5432,
        postgres_db="db",
        postgres_user="user",
        postgres_password="password",
        rabbitmq_host="localhost",
        rabbitmq_port=5672,
        rabbitmq_user="guest",
        rabbitmq_password="guest",
        rabbitmq_vhost="/",
        storage_root=tmp_path,
        upload_dir_name="uploads",
        report_dir_name="reports",
        chunk_size=1024,
    )


def test_save_upload_rejects_invalid_utf8_and_removes_partial_file(
    tmp_path: Path,
) -> None:
    """Проверяет откат частично записанного файла при невалидном UTF-8."""

    storage = LocalFileStorage(_build_settings(tmp_path))
    destination = tmp_path / "uploads" / "broken.txt"
    source = StubBinaryFile([b"\xd0\x9f\xd1\x80", b"\xff"])

    with pytest.raises(UnicodeDecodeError):
        asyncio.run(storage.save_upload(source=source, destination_path=destination))

    assert not destination.exists()
    assert source.closed is True
