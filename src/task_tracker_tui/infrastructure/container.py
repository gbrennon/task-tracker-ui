"""Dependency injection container and composition root for the application."""

from pathlib import Path

from task_tracker_tui.core.ports.task_repository import TaskRepository
from task_tracker_tui.core.services import (
    CompleteTaskService,
    CreateTaskService,
    GetAllTasksService,
    GetTaskService,
    ToggleTaskTimerService,
    UpdateTaskNotesService,
)
from task_tracker_tui.infrastructure.persistence.json_file_storage import JsonFileStorage
from task_tracker_tui.infrastructure.persistence.json_task_repository import JsonTaskRepository


class Container:
    """Simple dependency injection container."""

    def __init__(self):
        self._providers = {}

    def register(self, name, provider):
        self._providers[name] = provider

    def resolve(self, name):
        provider = self._providers.get(name)
        if provider is None:
            raise ValueError(f"No provider registered for {name}")
        return provider()


def create_composition_root() -> Container:
    """Create and configure the composition root with all dependencies."""
    container = Container()

    # Infrastructure
    tasks_file = Path("tasks.json")
    storage = JsonFileStorage(tasks_file)
    repository: TaskRepository = JsonTaskRepository(storage)

    # Core services
    container.register("task_repository", lambda: repository)
    container.register("create_task_service", lambda: CreateTaskService(repository))
    container.register("get_task_service", lambda: GetTaskService(repository))
    container.register("get_all_tasks_service", lambda: GetAllTasksService(repository))
    container.register("toggle_task_timer_service", lambda: ToggleTaskTimerService(repository))
    container.register("complete_task_service", lambda: CompleteTaskService(repository))
    container.register("update_task_notes_service", lambda: UpdateTaskNotesService(repository))

    return container


# Global container instance
container = create_composition_root()
