from typing import Protocol


class TaskDispatcher(Protocol):
    def dispatch_export_job(self, job_id: str) -> None: ...
