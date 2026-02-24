"""Task list widget for displaying and managing tasks."""

from textual.widgets import DataTable, Static
from textual.app import ComposeResult
from textual.message import Message
from textual.containers import Container, Vertical

from task_tracker_tui.core.models import Task
from task_tracker_tui.core.ports.get_all_tasks_port import GetAllTasksPort


class TaskListWidget(Vertical):
    """Widget for displaying a list of tasks in a table format."""

    class TaskSelected(Message):
        """Message emitted when a task is selected."""

        def __init__(self, task: Task) -> None:
            super().__init__()
            self.task = task

    def __init__(self, get_all_tasks_service: GetAllTasksPort, **kwargs):
        super().__init__(**kwargs)
        self.get_all_tasks_service = get_all_tasks_service
        self.tasks: list[Task] = []

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Static("[bold]\U0001f4cb Task List[/bold]\n")
        yield DataTable(id="tasks_table")

    async def on_mount(self) -> None:
        """Initialize the task list when widget is mounted."""
        await self.load_tasks()

    async def load_tasks(self) -> None:
        """Load all tasks from service and populate the table."""
        response = await self.get_all_tasks_service.execute()
        self.tasks = response.tasks
        self._populate_table()

    def _populate_table(self) -> None:
        """Populate the DataTable with task data."""
        table = self.query_one("#tasks_table", DataTable)
        table.clear()
        table.cursor_type = "row"
        table.zebra_stripes = True
        table.add_columns("#", "Task ID", "Status", "Time (min)", "Created")

        if not self.tasks:
            table.add_row("", "No tasks found", "", "", "")
        else:
            for i, task in enumerate(self.tasks):
                status = self._get_task_status(task)
                table.add_row(
                    str(i + 1),
                    task.task_id[:40],
                    status,
                    task.timer.format_elapsed(),
                    task.created_at.strftime("%Y-%m-%d %H:%M"),
                )
        table.focus()

    @staticmethod
    def _get_task_status(task: Task) -> str:
        """Get formatted status string for a task."""
        if task.is_completed():
            return "\u2713 Done"
        elif not task.timer.is_running:
            return "\u23f8 Paused"
        else:
            return "\u25b6 Active"

    def get_selected_task(self) -> Task | None:
        """Get the currently selected task, if any."""
        if not self.tasks:
            return None
        table = self.query_one("#tasks_table", DataTable)
        if table.cursor_row >= 0 and table.cursor_row < len(self.tasks):
            return self.tasks[table.cursor_row]
        return None

    def action_cursor_down(self) -> None:
        """Move cursor down in the table."""
        table = self.query_one("#tasks_table", DataTable)
        table.action_cursor_down()

    def action_cursor_up(self) -> None:
        """Move cursor up in the table."""
        table = self.query_one("#tasks_table", DataTable)
        table.action_cursor_up()

    def action_select(self) -> None:
        """Handle selection of the current task."""
        task = self.get_selected_task()
        if task:
            self.post_message(self.TaskSelected(task))
