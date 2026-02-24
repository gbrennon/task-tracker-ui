from textual.binding import Binding
from textual.widgets import Header, Footer, Static, Button, Label, TextArea
from textual.containers import Container, Horizontal
from textual import on

from task_tracker_tui.core.ports import NavigatorPort
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest, GetTaskPort
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesRequest, UpdateTaskNotesPort
from .app_screen import AppScreen


class EditNotesScreen(AppScreen):
    """Screen for editing task notes while the task is active."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("b", "cancel", "Back [b]"),
    ]

    def __init__(
        self,
        navigator: NavigatorPort,
        get_task_service: GetTaskPort,
        update_task_notes_service: UpdateTaskNotesPort,
        task_id: str | None = None,
        **kwargs
    ):
        super().__init__(navigator=navigator, **kwargs)
        self.get_task_service = get_task_service
        self.update_task_notes_service = update_task_notes_service
        self.task_id = task_id

    def compose(self):
        yield Header()
        yield Container(
            Static("[bold]Edit Notes[/bold]\n", id="title"),
            Label("Notes:"),
            TextArea(id="notes_input"),
            Static("", id="error"),
            Horizontal(
                Button("Save", variant="primary", id="save_btn"),
                Button("Cancel", variant="default", id="cancel_btn"),
                id="buttons"
            ),
            id="edit-notes-container"
        )
        yield Footer()

    async def on_mount(self):
        response = await self.get_task_service.execute(
            GetTaskRequest(task_id=self.task_id)
        )
        task = response.task
        if task and task.notes:
            self.query_one("#notes_input", TextArea).text = task.notes
        self.query_one("#notes_input", TextArea).focus()

    @on(Button.Pressed, "#save_btn")
    async def handle_save(self):
        notes = self.query_one("#notes_input", TextArea).text.strip()
        await self.update_task_notes_service.execute(
            UpdateTaskNotesRequest(task_id=self.task_id, notes=notes)
        )
        self.dismiss()

    @on(Button.Pressed, "#cancel_btn")
    def handle_cancel(self):
        self.dismiss()

    def action_cancel(self):
        self.dismiss()
