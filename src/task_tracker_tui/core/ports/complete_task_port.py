from dataclasses import dataclass
from typing import Protocol

from task_tracker_tui.core.models import Task


@dataclass(frozen=True)
class CompleteTaskRequest:
    task_id: str


@dataclass(frozen=True)
class CompleteTaskResponse:
    success: bool
    message: str
    task: Task | None = None


class CompleteTaskPort(Protocol):
    """Port for completing a task."""

    async def execute(self, request: CompleteTaskRequest) -> CompleteTaskResponse:
        """Complete a task by its ID."""
        ...
