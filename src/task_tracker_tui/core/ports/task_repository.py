
from typing import Protocol

from task_tracker_tui.core.models import Task


class TaskRepository(Protocol):
    """Task repository interface for tasks."""

    def save(self, task: Task) -> None:
        """Save or update a task."""
        ...

    def find_by_id(self, task_id: str) -> Task | None:
        """Find a task by its ID."""
        ...

    def find_all(self) -> list[Task]:
        """Get all tasks."""
        ...

    def delete(self, task_id: str) -> None:
        """Delete a task by ID."""
        ...
