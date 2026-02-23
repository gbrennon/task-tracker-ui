from textual.screen import Screen
from textual.binding import Binding
from textual.widgets import Header, Footer
from textual.containers import Container

from ..components.common_confirm import CommonConfirm
from ..components.task_list_widget import TaskListWidget
from ..router import ScreenName

class TaskListScreen(Screen):
    """Screen showing all tasks."""

    BINDINGS = [
        Binding("j", "cursor_down", "Down", show=False),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("b", "back", "Back [b]"),
        Binding("escape", "back", "Back [esc]", show=True),
        Binding("enter", "select", "View Details [enter]"),
        Binding("q", "quit", "Quit [q]"),
    ]

    def compose(self):
        yield Header()
        yield Container(
            TaskListWidget(id="task_list"),
            id="list-container"
        )
        yield Footer()

    def on_task_list_widget_task_selected(self, message: TaskListWidget.TaskSelected) -> None:
        """Handle task selection from the widget."""
        task = message.task
        # Use router to navigate instead of directly importing/creating screen
        if self.app.router:
            self.app.router.push_screen(ScreenName.TASK_DETAIL, task_id=task.task_id)
        else:
            # Fallback for when router is not initialized (shouldn't happen in normal flow)
            from .task_detail_screen import TaskDetailScreen
            self.app.push_screen(TaskDetailScreen(task.task_id))

    def action_cursor_down(self):
        widget = self.query_one("#task_list", TaskListWidget)
        widget.action_cursor_down()

    def action_cursor_up(self):
        widget = self.query_one("#task_list", TaskListWidget)
        widget.action_cursor_up()

    def action_back(self):
        self.app.pop_screen()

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
        def on_confirm():
            self.app.pop_screen()
        
        self.app.push_screen(
            CommonConfirm("Are you sure you want to quit?", on_confirm=on_confirm)
        )

