from typing import Protocol


class TaskDispatcher(Protocol):
    """Контракт диспетчера фоновых задач."""

    def dispatch_export_job(self, job_id: str) -> None: ...
