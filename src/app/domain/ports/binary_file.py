from typing import Protocol


class BinaryFile(Protocol):
    """Контракт асинхронно читаемого бинарного файла."""

    async def read(self, size: int = -1) -> bytes: ...

    async def seek(self, offset: int) -> int: ...

    async def close(self) -> None: ...
