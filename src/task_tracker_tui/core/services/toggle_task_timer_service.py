from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest, ToggleTaskTimerResponse, ToggleTaskTimerPort
from task_tracker_tui.core.ports.task_repository import TaskRepository


class ToggleTaskTimerService(ToggleTaskTimerPort):
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    async def execute(self, request: ToggleTaskTimerRequest) -> ToggleTaskTimerResponse:
        task = await self.repository.find_by_id(request.task_id)

        if not task:
            return ToggleTaskTimerResponse(message=f"Task with ID {request.task_id} not found")

        if task.timer.is_running:
            task.pause_timer()
            message = f"Task {request.task_id} timer paused successfully"
        else:
            task.start_timer()
            message = f"Task {request.task_id} timer resumed successfully"

        await self.repository.save(task)
        return ToggleTaskTimerResponse(message=message)
