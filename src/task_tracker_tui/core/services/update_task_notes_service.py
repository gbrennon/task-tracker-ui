from task_tracker_tui.core.ports.task_repository import TaskRepository
from task_tracker_tui.core.ports.update_task_notes_port import (
    UpdateTaskNotesRequest,
    UpdateTaskNotesResponse,
)


class UpdateTaskNotesService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    async def execute(self, request: UpdateTaskNotesRequest) -> UpdateTaskNotesResponse:
        task = await self.repository.find_by_id(request.task_id)

        if task is None:
            return UpdateTaskNotesResponse(
                success=False,
                message=f"Task with ID {request.task_id} not found"
            )

        task.notes = request.notes
        await self.repository.save(task)

        return UpdateTaskNotesResponse(
            success=True,
            message=f"Task notes updated successfully"
        )
