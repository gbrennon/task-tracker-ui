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
        screen = HomeScreen()
        assert screen is not None

    def test_home_screen_has_bindings(self):
        assert hasattr(HomeScreen, 'BINDINGS')

    def test_action_new_task_exists(self):
        screen = HomeScreen()
        assert hasattr(screen, 'action_new_task')

    def test_action_list_tasks_exists(self):
        screen = HomeScreen()
        assert hasattr(screen, 'action_list_tasks')

    def test_action_quit_exists(self):
        screen = HomeScreen()
        assert hasattr(screen, 'action_quit')


@pytest.mark.unit
class TestCreateTaskScreen:
    def test_create_task_screen_init(self):
        screen = CreateTaskScreen()
        assert screen is not None

    def test_create_task_screen_has_bindings(self):
        assert hasattr(CreateTaskScreen, 'BINDINGS')

    def test_action_cancel_exists(self):
        screen = CreateTaskScreen()
        assert hasattr(screen, 'action_cancel')


@pytest.mark.unit
class TestTaskListScreen:
    def test_task_list_screen_init(self):
        screen = TaskListScreen()
        assert screen is not None

    def test_task_list_screen_has_bindings(self):
        assert hasattr(TaskListScreen, 'BINDINGS')

    def test_action_select_exists(self):
        screen = TaskListScreen()
        assert hasattr(screen, 'action_select')

    def test_action_back_exists(self):
        screen = TaskListScreen()
        assert hasattr(screen, 'action_back')

    def test_action_quit_exists(self):
        screen = TaskListScreen()
        assert hasattr(screen, 'action_quit')


@pytest.mark.unit
class TestTaskDetailScreen:
    def test_task_detail_screen_init(self):
        screen = TaskDetailScreen(task_id="test-123")
        assert screen.task_id == "test-123"

    def test_task_detail_screen_default_init(self):
        screen = TaskDetailScreen()
        assert screen.task_id is None

    def test_task_detail_screen_has_bindings(self):
        assert hasattr(TaskDetailScreen, 'BINDINGS')

    def test_action_back_exists(self):
        screen = TaskDetailScreen()
        assert hasattr(screen, 'action_back')

    def test_action_quit_exists(self):
        screen = TaskDetailScreen()
        assert hasattr(screen, 'action_quit')


@pytest.mark.unit
class TestActiveTaskScreen:
    def test_active_task_screen_init(self):
        screen = ActiveTaskScreen(task_id="test-123")
        assert screen.task_id == "test-123"

    def test_active_task_screen_has_bindings(self):
        assert hasattr(ActiveTaskScreen, 'BINDINGS')


@pytest.mark.unit
class TestCompleteTaskScreen:
    def test_complete_task_screen_init(self):
        screen = CompleteTaskScreen(task_id="test-123")
        assert screen.task_id == "test-123"

    def test_complete_task_screen_has_bindings(self):
        assert hasattr(CompleteTaskScreen, 'BINDINGS')


@pytest.mark.unit
class TestTaskSummaryScreen:
    def test_task_summary_screen_init(self):
        screen = TaskSummaryScreen(task_summary="Summary")
        assert screen.task_summary == "Summary"


@pytest.mark.unit
class TestConfirmationScreen:
    def test_confirmation_screen_init(self):
        on_confirm = MagicMock()
        screen = ConfirmationScreen(message="Test", on_confirm=on_confirm)
        assert screen.message == "Test"
        assert screen.on_confirm == on_confirm
