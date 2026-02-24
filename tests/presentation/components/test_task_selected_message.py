"""Tests for TaskSelected message."""

import pytest

from task_tracker_tui.core.models import Task
from task_tracker_tui.presentation.components.task_selected_message import TaskSelected


@pytest.mark.unit
class TestTaskSelectedInit:
    """Test TaskSelected message initialisation."""

    def test_stores_task(self):
        task = Task(title="T", description="D", task_id="task-1", stage_uuid="uuid-1")
        message = TaskSelected(task)
        assert message.task is task

    def test_task_id_accessible_through_message(self):
        task = Task(title="T", description="D", task_id="task-42", stage_uuid="uuid-42")
        message = TaskSelected(task)
        assert message.task.task_id == "task-42"

    def test_different_tasks_produce_different_messages(self):
        task_a = Task(title="A", description="", task_id="a", stage_uuid="ua")
        task_b = Task(title="B", description="", task_id="b", stage_uuid="ub")
        msg_a = TaskSelected(task_a)
        msg_b = TaskSelected(task_b)
        assert msg_a.task is not msg_b.task
        assert msg_a.task.task_id != msg_b.task.task_id
