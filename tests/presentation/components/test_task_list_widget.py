"""Tests for TaskListWidget component."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from textual.widgets import DataTable

from task_tracker_tui.core.models import Task
from task_tracker_tui.presentation.components.task_list_widget import TaskListWidget


@pytest.mark.unit
class TestTaskListWidgetInit:
    """Test TaskListWidget initialization."""

    def test_task_list_widget_init(self):
        """Test TaskListWidget can be initialized."""
        mock_service = MagicMock()
        widget = TaskListWidget(get_all_tasks_service=mock_service)
        assert widget is not None
        assert widget.tasks == []

    def test_task_list_widget_init_with_id(self):
        """Test TaskListWidget can be initialized with id."""
        mock_service = MagicMock()
        widget = TaskListWidget(get_all_tasks_service=mock_service, id="my_task_list")
        assert widget.id == "my_task_list"

    def test_task_list_widget_compose(self):
        """Test TaskListWidget compose creates child widgets."""
        mock_service = MagicMock()
        widget = TaskListWidget(get_all_tasks_service=mock_service)
        children = list(widget.compose())
        assert len(children) == 2  # Static title + DataTable


@pytest.mark.unit
class TestTaskListWidgetStatusFormatting:
    """Test TaskListWidget task status formatting."""

    def test_get_task_status_completed(self):
        """Test status string for completed task."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="uuid")
        task.complete()
        status = TaskListWidget._get_task_status(task)
        assert "Done" in status

    def test_get_task_status_running(self):
        """Test status string for running task."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="uuid")
        task.start_timer()
        status = TaskListWidget._get_task_status(task)
        assert "Active" in status

    def test_get_task_status_paused(self):
        """Test status string for paused task."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="uuid")
        status = TaskListWidget._get_task_status(task)
        assert "Paused" in status


@pytest.mark.unit
class TestTaskListWidgetSelection:
    """Test TaskListWidget selection and navigation."""

    def test_get_selected_task_when_no_tasks(self):
        """Test getting selected task when list is empty."""
        mock_service = MagicMock()
        widget = TaskListWidget(get_all_tasks_service=mock_service)
        widget.tasks = []
        selected = widget.get_selected_task()
        assert selected is None

    def test_get_selected_task_with_tasks(self):
        """Test getting selected task from task list."""
        mock_service = MagicMock()
        widget = TaskListWidget(get_all_tasks_service=mock_service)
        task1 = Task(title="Task 1", description="Desc 1", task_id="1", stage_uuid="uuid1")
        task2 = Task(title="Task 2", description="Desc 2", task_id="2", stage_uuid="uuid2")
        widget.tasks = [task1, task2]
        
        # Mock the DataTable
        mock_table = MagicMock()
        mock_table.cursor_row = 0
        
        with patch.object(widget, 'query_one', return_value=mock_table):
            selected = widget.get_selected_task()
            assert selected == task1

    def test_get_selected_task_invalid_cursor(self):
        """Test getting selected task with invalid cursor position."""
        mock_service = MagicMock()
        widget = TaskListWidget(get_all_tasks_service=mock_service)
        task1 = Task(title="Task 1", description="Desc 1", task_id="1", stage_uuid="uuid1")
        widget.tasks = [task1]
        
        mock_table = MagicMock()
        mock_table.cursor_row = 10  # Out of bounds
        
        with patch.object(widget, 'query_one', return_value=mock_table):
            selected = widget.get_selected_task()
            assert selected is None


@pytest.mark.unit
class TestTaskListWidgetMessages:
    """Test TaskListWidget message emission."""

    def test_task_selected_message_contains_task(self):
        """Test TaskSelected message contains the task."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="uuid")
        message = TaskListWidget.TaskSelected(task)
        
        assert message.task == task
        assert message.task.task_id == "1"

    def test_action_select_with_task(self):
        """Test action_select emits TaskSelected message."""
        mock_service = MagicMock()
        widget = TaskListWidget(get_all_tasks_service=mock_service)
        task = Task(title="Task 1", description="Desc 1", task_id="1", stage_uuid="uuid1")
        widget.tasks = [task]
        
        messages = []
        widget.post_message = lambda msg: messages.append(msg)
        
        mock_table = MagicMock()
        mock_table.cursor_row = 0
        
        with patch.object(widget, 'query_one', return_value=mock_table):
            widget.action_select()
        
        assert len(messages) == 1
        assert messages[0].task.task_id == "1"

    def test_action_select_no_tasks(self):
        """Test action_select when no tasks."""
        mock_service = MagicMock()
        widget = TaskListWidget(get_all_tasks_service=mock_service)
        widget.tasks = []
        
        messages = []
        widget.post_message = lambda msg: messages.append(msg)
        
        widget.action_select()
        
        # Should not post message when no task selected
        assert len(messages) == 0
