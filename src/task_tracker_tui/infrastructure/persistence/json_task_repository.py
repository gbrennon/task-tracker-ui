"""Repository pattern for task persistence."""
from typing import List, Optional

from task_tracker_tui.core.models import Task
from task_tracker_tui.infrastructure.persistence.json_file_storage import JsonFileStorage


class JsonTaskRepository:
    """JSON file-based implementation of TaskRepository."""

    def __init__(self, json_file_storage: JsonFileStorage) -> None:
        self._json_file_storage = json_file_storage

    async def save(self, task: Task) -> None:
        """Save or update a task."""
        all_tasks = await self._load_all_tasks()
        task_dict = task.to_dict()
        updated = False

        for i, existing in enumerate(all_tasks):
            if existing["task_id"] == task.task_id:
                all_tasks[i] = task_dict
                updated = True
                break

        if not updated:
            all_tasks.append(task_dict)

        await self._save_all_tasks(all_tasks)

    async def find_by_id(self, task_id: str) -> Optional[Task]:
        """Find a task by its ID."""
        all_tasks = await self._load_all_tasks()
        for task_dict in all_tasks:
            if task_dict["task_id"] == task_id:
                return Task.from_dict(task_dict)
        return None

    async def find_all(self) -> List[Task]:
        """Get all tasks, sorted by creation date (newest first)."""
        all_tasks = await self._load_all_tasks()
        tasks = [Task.from_dict(data) for data in all_tasks]
        return sorted(tasks, key=lambda t: t.created_at, reverse=True)

    async def delete(self, task_id: str) -> None:
        """Delete a task by ID."""
        all_tasks = await self._load_all_tasks()
        filtered_tasks = [t for t in all_tasks if t["task_id"] != task_id]
        await self._save_all_tasks(filtered_tasks)

    async def _load_all_tasks(self) -> list[dict]:
        """Load all tasks from storage."""
        data = await self._json_file_storage.load()
        # Handle both dict format (with task_id keys) and list format
        if isinstance(data, dict):
            return list(data.values()) if data else []
        return data if isinstance(data, list) else []

    async def _save_all_tasks(self, tasks: list[dict]) -> None:
        """Save all tasks to storage."""
        # Store as list for easier indexing and iteration
        self._json_file_storage._file_path.write_text(
            __import__('json').dumps(tasks, indent=2)
        )
