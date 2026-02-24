"""Tests for TaskListWidget component."""

import pytest
from unittest.mock import MagicMock, patch

from task_tracker_tui.core.models import Task
from task_tracker_tui.presentation.components.task_list_widget import TaskListWidget
from task_tracker_tui.presentation.components.task_selected_message import TaskSelected


@pytest.mark.unit
class TestTaskListWidgetInit:
    """Test TaskListWidget initialization."""

    def test_init_with_no_tasks_defaults_to_empty(self):
        widget = TaskListWidget()
        assert widget.tasks == []

    def test_init_with_tasks(self):
        task = Task(title="T", description="D", task_id="1", stage_uuid="uuid")
        widget = TaskListWidget(tasks=[task])
        assert widget.tasks == [task]

    def test_init_with_id(self):
        widget = TaskListWidget(id="my_task_list")
        assert widget.id == "my_task_list"

    def test_compose_creates_two_children(self):
        widget = TaskListWidget()
        children = list(widget.compose())
        assert len(children) == 2  # Static title + DataTable


@pytest.mark.unit
class TestTaskListWidgetUpdateTasks:
    """Test TaskListWidget.update_tasks replaces data and refreshes."""

    def test_update_tasks_replaces_list(self):
        task1 = Task(title="T1", description="D", task_id="1", stage_uuid="u1")
        task2 = Task(title="T2", description="D", task_id="2", stage_uuid="u2")
        widget = TaskListWidget(tasks=[task1])

        mock_table = MagicMock()
        with patch.object(widget, "query_one", return_value=mock_table):
            widget.update_tasks([task1, task2])

        assert widget.tasks == [task1, task2]

    def test_update_tasks_calls_populate_table(self):
        widget = TaskListWidget()
        widget._populate_table = MagicMock()

        widget.update_tasks([])

        widget._populate_table.assert_called_once()


@pytest.mark.unit
class TestTaskListWidgetStatusFormatting:
    """Test task status label generation."""

    def test_status_completed(self):
        task = Task(title="T", description="D", task_id="1", stage_uuid="uuid")
        task.complete()
        assert "Done" in TaskListWidget._get_task_status(task)

    def test_status_running(self):
        task = Task(title="T", description="D", task_id="1", stage_uuid="uuid")
        task.start_timer()
        assert "Active" in TaskListWidget._get_task_status(task)

    def test_status_paused(self):
        task = Task(title="T", description="D", task_id="1", stage_uuid="uuid")
        assert "Paused" in TaskListWidget._get_task_status(task)


@pytest.mark.unit
class TestTaskListWidgetSelection:
    """Test task selection logic."""

    def test_get_selected_task_returns_none_when_empty(self):
        widget = TaskListWidget()
        assert widget.get_selected_task() is None

    def test_get_selected_task_returns_correct_task(self):
        task1 = Task(title="T1", description="D", task_id="1", stage_uuid="u1")
        task2 = Task(title="T2", description="D", task_id="2", stage_uuid="u2")
        widget = TaskListWidget(tasks=[task1, task2])

        mock_table = MagicMock()
        mock_table.cursor_row = 1
        with patch.object(widget, "query_one", return_value=mock_table):
            assert widget.get_selected_task() == task2

    def test_get_selected_task_returns_none_for_out_of_bounds_cursor(self):
        task = Task(title="T", description="D", task_id="1", stage_uuid="u1")
        widget = TaskListWidget(tasks=[task])

        mock_table = MagicMock()
        mock_table.cursor_row = 5
        with patch.object(widget, "query_one", return_value=mock_table):
            assert widget.get_selected_task() is None


@pytest.mark.unit
class TestTaskListWidgetActions:
    """Test cursor and select actions."""

    def test_action_cursor_down_delegates_to_table(self):
        widget = TaskListWidget()
        mock_table = MagicMock()
        with patch.object(widget, "query_one", return_value=mock_table):
            widget.action_cursor_down()
        mock_table.action_cursor_down.assert_called_once()

    def test_action_cursor_up_delegates_to_table(self):
        widget = TaskListWidget()
        mock_table = MagicMock()
        with patch.object(widget, "query_one", return_value=mock_table):
            widget.action_cursor_up()
        mock_table.action_cursor_up.assert_called_once()

    def test_action_select_posts_task_selected_message(self):
        task = Task(title="T", description="D", task_id="1", stage_uuid="u1")
        widget = TaskListWidget(tasks=[task])

        posted = []
        widget.post_message = lambda msg: posted.append(msg)

        mock_table = MagicMock()
        mock_table.cursor_row = 0
        with patch.object(widget, "query_one", return_value=mock_table):
            widget.action_select()

        assert len(posted) == 1
        assert isinstance(posted[0], TaskSelected)
        assert posted[0].task == task

    def test_action_select_does_not_post_when_no_tasks(self):
        widget = TaskListWidget()
        posted = []
        widget.post_message = lambda msg: posted.append(msg)
        widget.action_select()
        assert posted == []
