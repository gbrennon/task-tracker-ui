from textual.widgets import Static
from textual import on
from textual.app import ComposeResult
from textual.message import Message

from task_tracker_tui.core.ports.get_task_port import GetTaskRequest, GetTaskPort


class TaskTimerWidget(Static):
    """Widget to display the active task timer and details."""

    class Updated(Message):
        """Message emitted when the timer display is updated."""
        pass

    def __init__(self, task_id: str | None = None, get_task_service: GetTaskPort | None = None, **kwargs):
        super().__init__(**kwargs)
        self.task_id = task_id
        self.get_task_service = get_task_service
        self.current_task = None

    def compose(self) -> ComposeResult:
        yield Static(id="timer_display")

    async def update_display(self):
        """Update the timer display with current task information."""
        if not self.task_id:
            return

        response = await self.get_task_service.execute(
            GetTaskRequest(task_id=self.task_id)
        )
        task = response.task
        if not task:
            return
        self.current_task = task
        status = "[cyan]▶ Running[/cyan]" if task.timer.is_running else "[yellow]⏸ Paused[/yellow]"
        notes_line = f"[bold]Notes:[/bold] {task.notes}\n" if task.notes else ""
        display = (
            f"[bold cyan]⏱  Active Task[/bold cyan]\n\n"
            f"[bold]Task ID:[/bold] {task.task_id}\n"
            f"[bold]Stage UUID:[/bold] {task.stage_uuid}\n"
            f"[bold]Started:[/bold] {task.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"[bold]Status:[/bold] {status}\n\n"
            f"[bold yellow]{task.timer.format_elapsed()}[/bold yellow] minutes\n"
            f"{notes_line}"
        )
        self.query_one("#timer_display", Static).update(display)
        self.post_message(self.Updated())

    def on_mount(self):
        """Set up the widget when mounted."""
        self.update_display()
        self.set_interval(0.25, self.update_display)
