from dataclasses import dataclass
from typing import Protocol

from task_tracker_tui.core.models import Task


@dataclass(frozen=True)
class CreateTaskRequest:
    title: str
    description: str
    task_id: str | None = None
    stage_uuid: str | None = None

@dataclass(frozen=True)
class CreateTaskResponse:
    success: bool
    message: str
    task: Task | None = None

class CreateTaskPort(Protocol):
    async def execute(self, request: CreateTaskRequest) -> CreateTaskResponse:
        ...
