from textual.binding import Binding
from textual.widgets import Header, Footer
from textual.containers import Container

from task_tracker_tui.core.ports import NavigatorPort
from task_tracker_tui.core.ports.get_all_tasks_port import GetAllTasksPort
from ..components.task_list_widget import TaskListWidget
from ..components.common_confirm import CommonConfirm
from .app_screen import AppScreen

class TaskListScreen(AppScreen):
    """Screen showing all tasks."""

    BINDINGS = [
        Binding("j", "cursor_down", "Down", show=False),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("b", "back", "Back [b]"),
        Binding("escape", "back", "Back [esc]", show=True),
        Binding("enter", "select", "View Details [enter]"),
        Binding("q", "quit", "Quit [q]"),
    ]

    def __init__(
        self,
        navigator: NavigatorPort,
        get_all_tasks_service: GetAllTasksPort,
        **kwargs
    ):
        super().__init__(navigator=navigator, **kwargs)
        self.get_all_tasks_service = get_all_tasks_service

    def compose(self):
        yield Header()
        yield Container(
            TaskListWidget(get_all_tasks_service=self.get_all_tasks_service, id="task_list"),
            id="list-container"
        )
        yield Footer()

    def on_task_list_widget_task_selected(self, message: TaskListWidget.TaskSelected) -> None:
        """Handle task selection from the widget."""
        task = message.task
        # Emit navigation message instead of navigating directly
        self.navigator.navigate_to("task_detail", task_id=task.task_id)

    def action_cursor_down(self):
        widget = self.query_one("#task_list", TaskListWidget)
        widget.action_cursor_down()

    def action_cursor_up(self):
        widget = self.query_one("#task_list", TaskListWidget)
        widget.action_cursor_up()

    def action_back(self):
        self.navigator.pop_current_screen()

    def on_key(self, event):
        if event.key == "b":
            event.stop()
            self.action_back()
        elif event.key == "enter":
            event.stop()
            self.action_select()

    def action_select(self):
        widget = self.query_one("#task_list", TaskListWidget)
        widget.action_select()

    def action_quit(self):
        async def on_confirm():
            self.navigator.pop_current_screen()

        confirm = CommonConfirm("Are you sure you want to quit?", on_confirm=on_confirm)
        self.navigator.push_modal(confirm)
