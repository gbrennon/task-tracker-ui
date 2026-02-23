from task_tracker_tui.core.ports.get_task_port import GetTaskRequest, GetTaskResponse, GetTaskPort
from task_tracker_tui.core.ports.task_repository import TaskRepository

class GetTaskService(GetTaskPort):
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    async def execute(self, request: GetTaskRequest) -> GetTaskResponse:
        task = self.repository.find_by_id(request.task_id)
        return GetTaskResponse(task=task)
    
    async def get_task(self, request: GetTaskRequest) -> GetTaskResponse:
        """Alias for execute to match existing API."""
        return await self.execute(request)
