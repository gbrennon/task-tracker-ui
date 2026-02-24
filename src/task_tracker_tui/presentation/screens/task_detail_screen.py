from textual.binding import Binding
from textual.widgets import Header, Footer, Static, Button, Label
from textual.containers import VerticalScroll, Horizontal
from textual import on

from task_tracker_tui.core.ports import NavigatorPort
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest, GetTaskPort
from .app_screen import AppScreen


class TaskDetailScreen(AppScreen):
    """Read-only screen showing details of a completed task."""

    BINDINGS = [
        Binding("b", "back", "Back [b]"),
        Binding("escape", "back", "Back [esc]", show=True),
        Binding("j", "scroll_down", "Down", show=False),
        Binding("k", "scroll_up", "Up", show=False),
    ]

    def __init__(
        self,
        navigator: NavigatorPort,
        get_task_service: GetTaskPort,
        task_id: str | None = None,
        **kwargs
    ):
        super().__init__(navigator=navigator, **kwargs)
        self.get_task_service = get_task_service
        self.task_id = task_id

    def compose(self):
        yield Header()
        yield VerticalScroll(
            Static("[bold]Task Details[/bold]\n", id="title"),
            Label("Task ID:"),
            Static(id="field_task_id", classes="readonly-field"),
            Label("Stage UUID:"),
            Static(id="field_stage_uuid", classes="readonly-field"),
            Label("Created:"),
            Static(id="field_created", classes="readonly-field"),
            Label("Status:"),
            Static(id="field_status", classes="readonly-field"),
            Label("Elapsed Time:"),
            Static(id="field_elapsed", classes="readonly-field"),
            Label("Completed:"),
            Static(id="field_completed", classes="readonly-field"),
            Label("Notes:"),
            Static(id="field_notes", classes="readonly-field"),
            id="detail-container"
        )
        yield Horizontal(
            Button("Back", variant="default", id="back_btn"),
            id="buttons"
        )
        yield Footer()

    async def on_mount(self):
        await self._load_task()

    async def _load_task(self):
        response = await self.get_task_service.execute(
            GetTaskRequest(task_id=self.task_id)
        )
        task = response.task
        if not task:
            return
        self.query_one("#field_task_id", Static).update(task.task_id or "")
        self.query_one("#field_stage_uuid", Static).update(task.stage_uuid or "")
        self.query_one("#field_created", Static).update(
            task.created_at.strftime("%Y-%m-%d %H:%M:%S")
        )
        if task.is_completed():
            self.query_one("#field_status", Static).update("[green]\u2713 Completed[/green]")
        elif task.timer.is_running:
            self.query_one("#field_status", Static).update("[cyan]\u25b6 Running[/cyan]")
        else:
            self.query_one("#field_status", Static).update("[yellow]\u23f8 Paused[/yellow]")
        self.query_one("#field_elapsed", Static).update(
            f"[yellow]{task.timer.format_elapsed()}[/yellow] minutes"
        )
        if task.completed_at:
            self.query_one("#field_completed", Static).update(
                task.completed_at.strftime("%Y-%m-%d %H:%M:%S")
            )
        else:
            self.query_one("#field_completed", Static).update("[dim]Not completed[/dim]")
        self.query_one("#field_notes", Static).update(
            task.notes if task.notes else "[dim]No notes[/dim]"
        )

    def action_scroll_down(self):
        self.query_one("#detail-container", VerticalScroll).scroll_down()

    def action_scroll_up(self):
        self.query_one("#detail-container", VerticalScroll).scroll_up()

    @on(Button.Pressed, "#back_btn")
    def handle_back(self):
        self.navigator.pop_current_screen()

    def action_back(self):
        self.navigator.pop_current_screen()
