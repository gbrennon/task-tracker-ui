from textual.binding import Binding
from textual.widgets import Header, Footer, Static, Button, Label, TextArea
from textual.containers import (
    Container,
    Horizontal,
)
from textual import on

from task_tracker_tui.core.ports import NavigatorPort
from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest, CompleteTaskPort
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest, GetTaskPort
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesRequest, UpdateTaskNotesPort
from .app_screen import AppScreen


class CompleteTaskScreen(AppScreen):
    """Screen for completing a task with notes."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("b", "cancel", "Back [b]"),
    ]

    def __init__(
        self,
        navigator: NavigatorPort,
        get_task_service: GetTaskPort,
        update_task_notes_service: UpdateTaskNotesPort,
        complete_task_service: CompleteTaskPort,
        task_id: str | None = None,
        **kwargs
    ):
        super().__init__(navigator=navigator, **kwargs)
        self.get_task_service = get_task_service
        self.complete_task_service = complete_task_service
        self.update_task_notes_service = update_task_notes_service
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
        response = await self.get_task_service.execute(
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
            await self.update_task_notes_service.execute(
                UpdateTaskNotesRequest(task_id=self.task_id, notes=notes)
            )
        await self.complete_task_service.execute(
            CompleteTaskRequest(task_id=self.task_id)
        )
        self.dismiss()
        self.navigator.pop_current_screen()  # pop ActiveTaskScreen → back to home/list

    @on(Button.Pressed, "#cancel_btn")
    def handle_cancel(self):
        self.dismiss()

    def action_cancel(self):
        self.dismiss()
