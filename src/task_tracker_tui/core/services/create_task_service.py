from task_tracker_tui.core.models.task import Task
from task_tracker_tui.core.ports.create_task_port import CreateTaskRequest, CreateTaskResponse
from task_tracker_tui.core.ports.task_repository import TaskRepository


class CreateTaskService:
    def __init__(self, task_repository: TaskRepository):
        self.task_repository = task_repository

    async def execute(self, request: CreateTaskRequest) -> CreateTaskResponse:
        task = Task(
            title=request.title,
            description=request.description,
            task_id=request.task_id,
            stage_uuid=request.stage_uuid,
        )
        await self.task_repository.save(task)

        return CreateTaskResponse(success=True, message="Task created successfully.", task=task)
