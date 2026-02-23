from task_tracker_tui.core.ports.get_all_tasks_port import GetAllTasksResponse, GetAllTasksPort
from task_tracker_tui.core.ports.task_repository import TaskRepository


class GetAllTasksService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    async def execute(self) -> GetAllTasksResponse:
        tasks = await self.repository.find_all()
        return GetAllTasksResponse(tasks=tasks)
