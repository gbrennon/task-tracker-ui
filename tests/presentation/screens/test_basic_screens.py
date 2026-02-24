"""Tests for screen components."""

import pytest
from unittest.mock import MagicMock, Mock, patch

from task_tracker_tui.presentation.screens.home_screen import HomeScreen
from task_tracker_tui.presentation.screens.task_summary_screen import TaskSummaryScreen
from task_tracker_tui.presentation.screens.confirmation_screen import ConfirmationScreen


@pytest.mark.unit
class TestHomeScreen:
    def test_home_screen_init(self):
        """Test HomeScreen initialization."""
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        assert screen is not None
    
    def test_home_screen_compose(self):
        """Test HomeScreen compose creates widgets."""
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        widgets = list(screen.compose())
        assert len(widgets) > 0
    
    def test_home_screen_has_actions(self):
        """Test HomeScreen has action methods."""
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        assert hasattr(screen, 'action_task') or hasattr(screen, 'compose')
        assert hasattr(screen, 'compose')


@pytest.mark.unit
class TestTaskSummaryScreen:
    def test_task_summary_init(self):
        """Test TaskSummaryScreen initialization."""
        screen = TaskSummaryScreen(navigator=MagicMock(), task_summary="Summary text")
        assert screen.task_summary == "Summary text"
    
    def test_task_summary_init_empty(self):
        """Test TaskSummaryScreen with empty summary."""
        screen = TaskSummaryScreen(navigator=MagicMock(), task_summary="")
        assert screen.task_summary == ""
    
    def test_task_summary_compose(self):
        """Test TaskSummaryScreen compose creates widgets."""
        screen = TaskSummaryScreen(navigator=MagicMock(), task_summary="Test summary")
        widgets = list(screen.compose())
        assert len(widgets) > 0
    
    def test_task_summary_multiline(self):
        """Test TaskSummaryScreen with multiline summary."""
        summary = "Line 1\nLine 2\nLine 3"
        screen = TaskSummaryScreen(navigator=MagicMock(), task_summary=summary)
        assert screen.task_summary == summary
        widgets = list(screen.compose())
        assert len(widgets) > 0


@pytest.mark.unit
class TestConfirmationScreen:
    def test_confirmation_screen_init(self):
        """Test ConfirmationScreen initialization."""
        on_confirm = MagicMock()
        screen = ConfirmationScreen(message="Test", on_confirm=on_confirm)
        
        assert screen.message == "Test"
        assert screen.on_confirm == on_confirm
    
    def test_confirmation_screen_with_cancel(self):
        """Test ConfirmationScreen with cancel callback."""
        on_confirm = MagicMock()
        on_cancel = MagicMock()
        
        screen = ConfirmationScreen(
            message="Delete?",
            on_confirm=on_confirm,
            on_cancel=on_cancel
        )
        
        assert screen.message == "Delete?"
        assert screen.on_confirm == on_confirm
        assert screen.on_cancel == on_cancel
    
    def test_confirmation_screen_compose(self):
        """Test ConfirmationScreen compose creates widgets."""
        screen = ConfirmationScreen(message="Confirm?", on_confirm=MagicMock())
        widgets = list(screen.compose())
        assert len(widgets) > 0
    
    def test_confirmation_screen_multiple_instances(self):
        """Test multiple ConfirmationScreen instances."""
        screen1 = ConfirmationScreen(message="First", on_confirm=MagicMock())
        screen2 = ConfirmationScreen(message="Second", on_confirm=MagicMock())
        
        assert screen1.message == "First"
        assert screen2.message == "Second"
        assert screen1 is not screen2
    
    def test_confirmation_screen_without_cancel(self):
        """Test ConfirmationScreen without cancel callback."""
        on_confirm = MagicMock()
        screen = ConfirmationScreen(message="Confirm", on_confirm=on_confirm)
        
        assert screen.on_cancel is None
        widgets = list(screen.compose())
        assert len(widgets) > 0


@pytest.mark.unit
class TestHomeScreenActions:
    """Test HomeScreen action methods."""
    
    def test_home_screen_has_bindings(self):
        """Test HomeScreen has key bindings defined."""
        assert hasattr(HomeScreen, 'BINDINGS')
        assert len(HomeScreen.BINDINGS) > 0
    
    def test_home_screen_has_action_methods(self):
        """Test HomeScreen has action methods."""
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        assert hasattr(screen, 'action_task')
        assert hasattr(screen, 'action_list_tasks')
        assert hasattr(screen, 'action_quit')
    
    def test_home_screen_action_methods_callable(self):
        """Test that action methods are callable."""
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        assert callable(screen.action_task)
        assert callable(screen.action_list_tasks)
        assert callable(screen.action_quit)


@pytest.mark.unit
class TestQKeyExclusiveToHomeScreen:
    """q key must only be bound on HomeScreen — all other screens use b to go back."""

    def _bound_keys(self, screen_class):
        return [b.key for b in screen_class.BINDINGS]

    def test_home_screen_has_q_binding(self):
        from task_tracker_tui.presentation.screens.home_screen import HomeScreen
        assert "q" in self._bound_keys(HomeScreen)

    def test_active_task_screen_has_no_q_binding(self):
        from task_tracker_tui.presentation.screens.active_task_screen import ActiveTaskScreen
        assert "q" not in self._bound_keys(ActiveTaskScreen)

    def test_task_list_screen_has_no_q_binding(self):
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        assert "q" not in self._bound_keys(TaskListScreen)

    def test_task_detail_screen_has_no_q_binding(self):
        from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
        assert "q" not in self._bound_keys(TaskDetailScreen)

    def test_task_summary_screen_has_no_q_binding(self):
        from task_tracker_tui.presentation.screens.task_summary_screen import TaskSummaryScreen
        assert "q" not in self._bound_keys(TaskSummaryScreen)

    def test_create_task_screen_has_no_q_binding(self):
        from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
        assert "q" not in self._bound_keys(CreateTaskScreen)

    def test_complete_task_screen_has_no_q_binding(self):
        from task_tracker_tui.presentation.screens.complete_task_screen import CompleteTaskScreen
        assert "q" not in self._bound_keys(CompleteTaskScreen)
