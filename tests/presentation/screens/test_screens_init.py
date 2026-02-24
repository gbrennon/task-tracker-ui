"""Tests for presentation screens - simple unit tests."""

import pytest
from unittest.mock import MagicMock

from task_tracker_tui.presentation.screens.home_screen import HomeScreen
from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
from task_tracker_tui.presentation.screens.active_task_screen import ActiveTaskScreen
from task_tracker_tui.presentation.screens.complete_task_screen import CompleteTaskScreen
from task_tracker_tui.presentation.screens.task_summary_screen import TaskSummaryScreen
from task_tracker_tui.presentation.screens.confirmation_screen import ConfirmationScreen


@pytest.mark.unit
class TestHomeScreen:
    def test_home_screen_init(self):
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        assert screen is not None

    def test_home_screen_has_bindings(self):
        assert hasattr(HomeScreen, 'BINDINGS')

    def test_action_task_exists(self):
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        assert hasattr(screen, 'action_task')

    def test_action_list_tasks_exists(self):
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        assert hasattr(screen, 'action_list_tasks')

    def test_action_quit_exists(self):
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        assert hasattr(screen, 'action_quit')


@pytest.mark.unit
class TestCreateTaskScreen:
    def test_create_task_screen_init(self):
        mock_service = MagicMock()
        screen = CreateTaskScreen(navigator=MagicMock(), create_task_service=mock_service)
        assert screen is not None

    def test_create_task_screen_has_bindings(self):
        assert hasattr(CreateTaskScreen, 'BINDINGS')

    def test_action_cancel_exists(self):
        mock_service = MagicMock()
        screen = CreateTaskScreen(navigator=MagicMock(), create_task_service=mock_service)
        assert hasattr(screen, 'action_cancel')


@pytest.mark.unit
class TestTaskListScreen:
    def test_task_list_screen_init(self):
        mock_service = MagicMock()
        screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
        assert screen is not None

    def test_task_list_screen_has_bindings(self):
        assert hasattr(TaskListScreen, 'BINDINGS')

    def test_action_select_exists(self):
        mock_service = MagicMock()
        screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
        assert hasattr(screen, 'action_select')

    def test_action_back_exists(self):
        mock_service = MagicMock()
        screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
        assert hasattr(screen, 'action_back')

    def test_action_quit_not_bound(self):
        """q should not be a bound key in TaskListScreen — only HomeScreen has quit."""
        bound_keys = [b.key for b in TaskListScreen.BINDINGS]
        assert "q" not in bound_keys


@pytest.mark.unit
class TestTaskDetailScreen:
    def test_task_detail_screen_init(self):
        mock_get = MagicMock()
        mock_toggle = MagicMock()
        screen = TaskDetailScreen(navigator=MagicMock(), get_task_service=mock_get, task_id="test-123")
        assert screen.task_id == "test-123"

    def test_task_detail_screen_default_init(self):
        mock_get = MagicMock()
        mock_toggle = MagicMock()
        screen = TaskDetailScreen(navigator=MagicMock(), get_task_service=mock_get)
        assert screen.task_id is None

    def test_task_detail_screen_has_bindings(self):
        assert hasattr(TaskDetailScreen, 'BINDINGS')

    def test_action_back_exists(self):
        mock_get = MagicMock()
        screen = TaskDetailScreen(navigator=MagicMock(), get_task_service=mock_get)
        assert hasattr(screen, 'action_back')

    def test_action_quit_not_bound(self):
        """q should not be a bound key in TaskDetailScreen — only HomeScreen has quit."""
        bound_keys = [b.key for b in TaskDetailScreen.BINDINGS]
        assert "q" not in bound_keys


@pytest.mark.unit
class TestActiveTaskScreen:
    def test_active_task_screen_init(self):
        mock_toggle = MagicMock()
        mock_get = MagicMock()
        screen = ActiveTaskScreen(navigator=MagicMock(), toggle_task_timer_service=mock_toggle, get_task_service=mock_get, task_id="test-123")
        assert screen.task_id == "test-123"

    def test_active_task_screen_has_bindings(self):
        assert hasattr(ActiveTaskScreen, 'BINDINGS')


@pytest.mark.unit
class TestCompleteTaskScreen:
    def test_complete_task_screen_init(self):
        mock_get = MagicMock()
        mock_update = MagicMock()
        mock_complete = MagicMock()
        screen = CompleteTaskScreen(navigator=MagicMock(), get_task_service=mock_get, update_task_notes_service=mock_update, complete_task_service=mock_complete, task_id="test-123")
        assert screen.task_id == "test-123"

    def test_complete_task_screen_has_bindings(self):
        assert hasattr(CompleteTaskScreen, 'BINDINGS')


@pytest.mark.unit
class TestTaskSummaryScreen:
    def test_task_summary_screen_init(self):
        screen = TaskSummaryScreen(navigator=MagicMock(), task_summary="Summary")
        assert screen.task_summary == "Summary"


@pytest.mark.unit
class TestConfirmationScreen:
    def test_confirmation_screen_init(self):
        on_confirm = MagicMock()
        screen = ConfirmationScreen(message="Test", on_confirm=on_confirm)
        assert screen.message == "Test"
        assert screen.on_confirm == on_confirm
