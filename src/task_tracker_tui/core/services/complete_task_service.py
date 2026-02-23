from task_tracker_tui.core.models import Task
from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest, CompleteTaskResponse
from task_tracker_tui.core.ports.task_repository import TaskRepository


class CompleteTaskService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    async def execute(self, request: CompleteTaskRequest) -> CompleteTaskResponse:
        task = await self.repository.find_by_id(request.task_id)

        if task is None:
            return CompleteTaskResponse(
                success=False,
                message=f"Task with ID {request.task_id} not found",
                task=None
            )

        task.complete()
        await self.repository.save(task)

        return CompleteTaskResponse(
            success=True,
            message=f"Task {request.task_id} completed successfully",
            task=task
        )
