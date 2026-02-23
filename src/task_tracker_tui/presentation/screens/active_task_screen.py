from textual.screen import Screen
from textual.binding import Binding
from textual.widgets import Header, Footer
from textual.containers import Container

from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest
from ..components.common_confirm import CommonConfirm
from ..router import ScreenName
from ..components.task_timer_widget import TaskTimerWidget
from ..components.task_action_bar import TaskActionBar


class ActiveTaskScreen(Screen):
    """Screen for actively tracking a task."""

    BINDINGS = [
        Binding("p", "toggle_pause", "Pause/Resume"),
        Binding("c", "complete", "Complete"),
        Binding("q", "back_to_menu", "Back to Menu"),
    ]

    def __init__(self, task_id: str = None):
        super().__init__()
        self.task_id = task_id

    def _on_pause_resume(self):
        """Handle pause/resume from action bar."""
        if not hasattr(self, 'current_task'):
            return
        if self.current_task.timer.is_running:
            async def do_toggle():
                await self.app.toggle_task_timer_service.execute(
                    ToggleTaskTimerRequest(task_id=self.task_id)
                )
                self.timer_widget.update_display()
            self.app.push_screen(
                CommonConfirm(
                    "Pause this task?",
                    on_confirm=do_toggle
                )
            )
        else:
            async def do_toggle():
                await self.app.toggle_task_timer_service.execute(
                    ToggleTaskTimerRequest(task_id=self.task_id)
                )
                self.timer_widget.update_display()
            from ..components.common_confirm import CommonConfirm
            self.app.push_screen(
                CommonConfirm(
                    "Resume this task?",
                    on_confirm=do_toggle
                )
            )

    def _on_complete(self):
        """Handle complete from action bar."""
        if not hasattr(self, 'current_task'):
            return
        self.app.router.push_screen(ScreenName.COMPLETE_TASK, task_id=self.task_id)

    def _on_back(self):
        """Handle back from action bar."""
        self.app.pop_screen()

    def compose(self):
        yield Header()
        yield Container(
            TaskTimerWidget(self.task_id, id="timer_widget"),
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

    def on_mount(self):
        self.timer_widget = self.query_one("#timer_widget", TaskTimerWidget)
        self.action_bar = self.query_one("#action_bar", TaskActionBar)

    def on_timer_widget_updated(self, event: TaskTimerWidget.Updated):
        """Handle timer widget updates to sync action bar button state."""
        self.current_task = self.timer_widget.current_task
        if self.current_task:
            self.action_bar.update_button_state(self.current_task.timer.is_running)

    def action_toggle_pause(self):
        self._on_pause_resume()

    def action_complete(self):
        self._on_complete()

    def action_back_to_menu(self):
        pass
