from textual.binding import Binding
from textual.widgets import Header, Footer
from textual.containers import Container

from task_tracker_tui.core.ports import NavigatorPort
from task_tracker_tui.core.ports.toggle_task_timer_port import (
    ToggleTaskTimerPort,
    ToggleTaskTimerRequest,
)
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest, GetTaskPort
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesPort
from ..components.task_timer_widget import TaskTimerWidget
from ..components.task_action_bar import TaskActionBar
from .app_screen import AppScreen


class ActiveTaskScreen(AppScreen):
    """Screen for actively tracking a task."""

    BINDINGS = [
        Binding("p", "toggle_pause", "Pause/Resume"),
        Binding("c", "complete", "Complete"),
        Binding("n", "edit_notes", "Notes [n]"),
        Binding("b", "back_to_menu", "Back [b]"),
    ]

    def __init__(
        self,
        navigator: NavigatorPort,
        toggle_task_timer_service: ToggleTaskTimerPort,
        get_task_service: GetTaskPort,
        update_task_notes_service: UpdateTaskNotesPort,
        task_id: str | None = None,
        **kwargs
    ):
        super().__init__(navigator=navigator, **kwargs)
        self.get_task_service = get_task_service
        self.toggle_task_timer_service = toggle_task_timer_service
        self.update_task_notes_service = update_task_notes_service
        self.task_id = task_id

    async def _fetch_task(self):
        if not self.task_id:
            return None
        response = await self.get_task_service.execute(
            GetTaskRequest(task_id=self.task_id)
        )
        return response.task

    async def _auto_resume(self) -> None:
        """Resume the task if it is paused and not yet completed."""
        task = await self._fetch_task()
        if task and not task.is_completed() and not task.timer.is_running:
            await self.toggle_task_timer_service.execute(
                ToggleTaskTimerRequest(task_id=self.task_id)
            )

    async def _auto_pause(self) -> None:
        """Pause the task if it is currently running."""
        task = await self._fetch_task()
        if task and not task.is_completed() and task.timer.is_running:
            await self.toggle_task_timer_service.execute(
                ToggleTaskTimerRequest(task_id=self.task_id)
            )

    def _on_pause_resume(self):
        """Toggle pause/resume directly without confirmation."""
        async def _do_toggle():
            await self.toggle_task_timer_service.execute(
                ToggleTaskTimerRequest(task_id=self.task_id)
            )
            await self.timer_widget.update_display()

        self.run_worker(_do_toggle)

    def _on_edit_notes(self):
        """Handle edit notes navigation."""
        self.navigator.navigate_to("edit_notes", task_id=self.task_id)

    def _on_complete(self):
        """Handle complete from action bar."""
        if not hasattr(self, 'current_task'):
            return
        self.navigator.navigate_to("complete_task", task_id=self.task_id)

    def _on_back(self):
        """Handle back from action bar."""
        self.navigator.pop_current_screen()

    def compose(self):
        yield Header()
        yield Container(
            TaskTimerWidget(self.task_id, get_task_service=self.get_task_service, id="timer_widget"),
            TaskActionBar(
                self.task_id,
                on_pause_resume=self._on_pause_resume,
                on_complete=self._on_complete,
                on_back=self._on_back,
                id="action_bar"
            ),
            id="active-container"
        )
        yield Footer()

    async def on_mount(self) -> None:
        self.timer_widget = self.query_one("#timer_widget", TaskTimerWidget)
        self.action_bar = self.query_one("#action_bar", TaskActionBar)
        await self._auto_resume()

    async def on_screen_resume(self) -> None:
        """Called when this screen returns to the top of the stack."""
        await self._auto_resume()

    async def on_screen_suspend(self) -> None:
        """Called when another screen is pushed on top of this one."""
        await self._auto_pause()

    async def on_unmount(self) -> None:
        """Called when this screen is popped off the stack."""
        await self._auto_pause()

    def on_task_timer_widget_updated(self, event: TaskTimerWidget.Updated):
        """Handle timer widget updates to sync action bar button state."""
        self.current_task = self.timer_widget.current_task
        if self.current_task:
            self.action_bar.update_button_state(self.current_task.timer.is_running)

    def action_edit_notes(self):
        self._on_edit_notes()

    def action_toggle_pause(self):
        self._on_pause_resume()

    def action_complete(self):
        self._on_complete()

    def action_back_to_menu(self):
        self.navigator.pop_current_screen()
