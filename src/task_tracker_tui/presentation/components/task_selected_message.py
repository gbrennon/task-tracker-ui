"""Message emitted when a task is selected in the task list."""

from textual.message import Message

from task_tracker_tui.core.models import Task


class TaskSelected(Message):
    """Message emitted when a task is selected."""

    def __init__(self, task: Task) -> None:
        super().__init__()
        self.task = task
