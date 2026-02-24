from textual.binding import Binding
from textual.widgets import Header, Footer
from textual.containers import Container

from task_tracker_tui.core.ports import NavigatorPort
from task_tracker_tui.core.ports.get_all_tasks_port import GetAllTasksPort
from ..components.task_list_widget import TaskListWidget
from ..components.task_selected_message import TaskSelected
from .app_screen import AppScreen

class TaskListScreen(AppScreen):
    """Screen showing all tasks."""

    BINDINGS = [
        Binding("j", "cursor_down", "Down", show=False),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("b", "back", "Back [b]"),
        Binding("escape", "back", "Back [esc]", show=True),
        Binding("enter", "select", "View Details [enter]"),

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
            TaskListWidget(id="task_list"),
            id="list-container"
        )
        yield Footer()

    async def on_mount(self) -> None:
        """Fetch tasks and push them into the dumb widget."""
        await self._reload_tasks()

    async def on_screen_resume(self) -> None:
        """Reload tasks whenever this screen returns to the top of the stack."""
        await self._reload_tasks()

    async def _reload_tasks(self) -> None:
        response = await self.get_all_tasks_service.execute()
        self.query_one("#task_list", TaskListWidget).update_tasks(response.tasks)

    def on_task_selected(self, message: TaskSelected) -> None:
        """Route to active task screen or read-only detail based on completion status."""
        task = message.task
        if task.is_completed():
            self.navigator.navigate_to("task_detail", task_id=task.task_id)
        else:
            self.navigator.navigate_to("active_task", task_id=task.task_id)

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
