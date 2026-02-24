from textual.containers import (
    Container,
    Horizontal,
)
from textual.binding import Binding
from textual.widgets import Header, Footer, Static, Button, Input, Label
from textual import on

from task_tracker_tui.core.ports import NavigatorPort
from task_tracker_tui.core.ports.create_task_port import CreateTaskRequest, CreateTaskPort
from .app_screen import AppScreen

class CreateTaskScreen(AppScreen):
    """Screen for creating a new task."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("b", "cancel", "Back [b]"),
    ]

    def __init__(
        self,
        navigator: NavigatorPort,
        create_task_service: CreateTaskPort,
        **kwargs
    ):
        super().__init__(navigator=navigator, **kwargs)
        self.create_task_service = create_task_service

    def compose(self):
        yield Header()
        yield Container(
            Static("[bold]Create New Task[/bold]\n", id="title"),
            Static("\U0001f4dd Enter task details:\n"),
            Label("Task ID:"),
            Input(placeholder="e.g., bb70ba41-250a-4bd5-9fbb-d7fb56346f64", id="task_id"),
            Label("Stage UUID:"),
            Input(placeholder="e.g., 531d37f4-26f4-4dfc-97e2-bae6f52d920e", id="stage_uuid"),
            Static("", id="error"),
            Horizontal(
                Button("Create", variant="primary", id="create_btn"),
                Button("Cancel", variant="default", id="cancel_btn"),
                id="buttons"
            ),
            id="create-container"
        )
        yield Footer()

    def on_mount(self):
        self.query_one("#task_id", Input).focus()

    @on(Button.Pressed, "#create_btn")
    async def handle_create(self):
        task_id = self.query_one("#task_id", Input).value.strip()
        stage_uuid = self.query_one("#stage_uuid", Input).value.strip()
        error_widget = self.query_one("#error", Static)

        if not task_id:
            error_widget.update("[red]Task ID is required![/red]")
            return
        if not stage_uuid:
            error_widget.update("[red]Stage UUID is required![/red]")
            return

        request = CreateTaskRequest(
            title=task_id,
            description="",
            task_id=task_id,
            stage_uuid=stage_uuid,
        )

        response = await self.create_task_service.execute(request)

        self.dismiss()
        self.navigator.navigate_to("active_task", task_id=task_id)

    @on(Button.Pressed, "#cancel_btn")
    def handle_cancel(self):
        self.dismiss()

    def action_cancel(self):
        self.dismiss()
