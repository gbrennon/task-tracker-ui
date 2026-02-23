from dataclasses import dataclass
from typing import Protocol
from task_tracker_tui.core.models import Task


@dataclass(frozen=True)
class GetAllTasksRequest:
    pass

@dataclass(frozen=True)
class GetAllTasksResponse:
    tasks: list[Task]

class GetAllTasksPort(Protocol):
    async def execute(self, request: GetAllTasksRequest) -> GetAllTasksResponse:
        ...
