from textual.binding import Binding
from textual.widgets import Header, Footer, Static, Button, Label
from textual.containers import (
    Container,
    Horizontal,
)
from textual import on

from task_tracker_tui.core.ports import NavigatorPort
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest, GetTaskPort
from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest, ToggleTaskTimerPort
from ..components.common_confirm import CommonConfirm
from .app_screen import AppScreen


class TaskDetailScreen(AppScreen):
    """Screen showing task details in read-only form."""

    BINDINGS = [
        Binding("h", "focus_previous", "Prev Button"),
        Binding("b", "back", "Back [b]"),
        Binding("escape", "back", "Back [esc]", show=True),
        Binding("p", "toggle_pause", "Pause/Resume", show=True),
        Binding("c", "complete", "Complete", show=True),
        Binding("q", "quit", "Quit"),
        Binding("j", "scroll_down", "Down", show=False),
        Binding("k", "scroll_up", "Up", show=False),
    ]

    def __init__(
        self,
        navigator: NavigatorPort,
        get_task_service: GetTaskPort,
        toggle_task_timer_service: ToggleTaskTimerPort,
        task_id: str | None = None,
        **kwargs
    ):
        super().__init__(navigator=navigator, **kwargs)
        self.get_task_service = get_task_service
        self.toggle_task_timer_service = toggle_task_timer_service
        self.task_id = task_id

    def action_h(self):
        self.focus_previous()

    def action_l(self):
        self.focus_next()

    def compose(self):
        yield Header()
        yield Container(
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
            Button("Pause/Resume", variant="default", id="pause_btn"),
            Button("Complete", variant="primary", id="complete_btn"),
            Button("Back", variant="default", id="back_btn"),
            id="buttons"
        )
        yield Footer()

    def on_mount(self):
        self.update_display()
        self.set_interval(0.25, self.update_display)

    async def update_display(self):
        response = await self.get_task_service.execute(
            GetTaskRequest(task_id=self.task_id)
        )
        task = response.task
        if not task:
            return
        self.current_task = task
        self.query_one("#field_task_id", Static).update(task.task_id)
        self.query_one("#field_stage_uuid", Static).update(task.stage_uuid)
        self.query_one("#field_created", Static).update(
            task.created_at.strftime("%Y-%m-%d %H:%M:%S")
        )
        if task.is_completed():
            status = "[green]\u2713 Completed[/green]"
        elif task.timer.is_running:
            status = "[cyan]\u25b6 Running[/cyan]"
        else:
            status = "[yellow]\u23f8 Paused[/yellow]"
        self.query_one("#field_status", Static).update(status)
        self.query_one("#field_elapsed", Static).update(
            f"[yellow]{task.timer.format_elapsed()}[/yellow] minutes"
        )
        if task.completed_at:
            self.query_one("#field_completed", Static).update(
                task.completed_at.strftime("%Y-%m-%d %H:%M:%S")
            )
        else:
            self.query_one("#field_completed", Static).update("[dim]Not completed[/dim]")
        if task.notes:
            self.query_one("#field_notes", Static).update(task.notes)
        else:
            self.query_one("#field_notes", Static).update("[dim]No notes[/dim]")
        pause_btn = self.query_one("#pause_btn", Button)
        complete_btn = self.query_one("#complete_btn", Button)
        if task.is_completed():
            pause_btn.disabled = True
            complete_btn.disabled = True
        else:
            pause_btn.disabled = False
            complete_btn.disabled = False
            if task.timer.is_running:
                pause_btn.label = "Pause"
            else:
                pause_btn.label = "Resume"

    @on(Button.Pressed, "#pause_btn")
    def handle_pause(self):
        if not hasattr(self, 'current_task') or self.current_task.is_completed():
            return
        
        async def on_confirm():
            await self.toggle_task_timer_service.execute(
                ToggleTaskTimerRequest(task_id=self.task_id)
            )
            await self.update_display()

        action = "Pause" if self.current_task.timer.is_running else "Resume"
        message_text = f"{action} this task?"
        confirm = CommonConfirm(message_text, on_confirm=on_confirm)
        self.navigator.push_modal(confirm)

    @on(Button.Pressed, "#complete_btn")
    def handle_complete(self):
        if not hasattr(self, 'current_task') or self.current_task.is_completed():
            return
        self.navigator.navigate_to("complete_task", task_id=self.task_id)

    @on(Button.Pressed, "#back_btn")
    def handle_back(self):
        self.navigator.pop_current_screen()

    def action_toggle_pause(self):
        pause_btn = self.query_one("#pause_btn", Button)
        if not pause_btn.disabled:
            self.handle_pause()

    def action_complete(self):
        complete_btn = self.query_one("#complete_btn", Button)
        if not complete_btn.disabled:
            self.handle_complete()

    def action_back(self):
        self.navigator.pop_current_screen()

    def action_quit(self):
        async def do_quit():
            self.navigator.exit_application()
        
        confirm = CommonConfirm("Are you sure you want to quit?", on_confirm=do_quit)
        self.navigator.push_modal(confirm)
