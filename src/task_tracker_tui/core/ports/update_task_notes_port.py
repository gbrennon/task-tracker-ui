from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class UpdateTaskNotesRequest:
    task_id: str
    title: str | None = None
    description: str | None = None
    notes: str | None = None

@dataclass(frozen=True)
class UpdateTaskNotesResponse:
    success: bool
    message: str


class UpdateTaskNotesPort(Protocol):
    """Port for updating task notes."""

    async def execute(self, request: UpdateTaskNotesRequest) -> UpdateTaskNotesResponse:
        """Update the notes of a task."""
        ...
