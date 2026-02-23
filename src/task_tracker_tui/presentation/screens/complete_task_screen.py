from textual.screen import Screen
from textual.binding import Binding
from textual.widgets import Header, Footer, Static, Button, Label, TextArea
from textual.containers import (
    Container,
    Horizontal,
)
from textual import on

from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesRequest
from ..router import ScreenName


class CompleteTaskScreen(Screen):
    """Screen for completing a task with notes."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(self, task_id: str = None):
        super().__init__()
        self.task_id = task_id

    def compose(self):
        yield Header()
        yield Container(
            Static("[bold]Complete Task[/bold]\n", id="title"),
            Static(id="task_summary"),
            Label("Notes (optional):"),
            TextArea(id="notes_input"),
            Static("", id="error"),
            Horizontal(
                Button("Complete", variant="primary", id="complete_btn"),
                Button("Cancel", variant="default", id="cancel_btn"),
                id="buttons"
            ),
            id="complete-container"
        )
        yield Footer()

    async def on_mount(self):
        response = await self.app.get_task_service.get_task(
            GetTaskRequest(task_id=self.task_id)
        )
        task = response.task
        if task:
            summary = (
                f"[cyan]Task ID:[/cyan] {task.task_id}\n"
                f"[cyan]Stage UUID:[/cyan] {task.stage_uuid}\n"
                f"[cyan]Elapsed Time:[/cyan] [yellow]{task.timer.format_elapsed()}[/yellow] minutes\n"
            )
            self.query_one("#task_summary", Static).update(summary)
            if task.notes:
                self.query_one("#notes_input", TextArea).text = task.notes
        self.query_one("#notes_input", TextArea).focus()

    @on(Button.Pressed, "#complete_btn")
    async def handle_complete(self):
        notes = self.query_one("#notes_input", TextArea).text.strip()
        if notes:
            await self.app.update_task_notes_service.execute(
                UpdateTaskNotesRequest(task_id=self.task_id, notes=notes)
            )
        await self.app.complete_task_service.execute(
            CompleteTaskRequest(task_id=self.task_id)
        )
        self.app.pop_screen()
        self.app.pop_screen()
        self.app.router.push_screen(ScreenName.TASK_DETAIL, task_id=self.task_id)

    @on(Button.Pressed, "#cancel_btn")
    def handle_cancel(self):
        self.app.pop_screen()

    def action_cancel(self):
        self.app.pop_screen()
