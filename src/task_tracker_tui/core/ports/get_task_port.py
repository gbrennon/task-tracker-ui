from dataclasses import dataclass
from typing import Protocol, Optional
from task_tracker_tui.core.models import Task

@dataclass(frozen=True)
class GetTaskRequest:
    task_id: str

@dataclass(frozen=True)
class GetTaskResponse:
    task: Optional[Task]

class GetTaskPort(Protocol):
    async def execute(self, request: GetTaskRequest) -> GetTaskResponse:
        ...

