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
        screen = HomeScreen()
        assert screen is not None
    
    def test_home_screen_compose(self):
        """Test HomeScreen compose creates widgets."""
        screen = HomeScreen()
        widgets = list(screen.compose())
        assert len(widgets) > 0
    
    def test_home_screen_has_actions(self):
        """Test HomeScreen has action methods."""
        screen = HomeScreen()
        assert hasattr(screen, 'action_new_task') or hasattr(screen, 'compose')
        assert hasattr(screen, 'compose')


@pytest.mark.unit
class TestTaskSummaryScreen:
    def test_task_summary_init(self):
        """Test TaskSummaryScreen initialization."""
        screen = TaskSummaryScreen(task_summary="Summary text")
        assert screen.task_summary == "Summary text"
    
    def test_task_summary_init_empty(self):
        """Test TaskSummaryScreen with empty summary."""
        screen = TaskSummaryScreen(task_summary="")
        assert screen.task_summary == ""
    
    def test_task_summary_compose(self):
        """Test TaskSummaryScreen compose creates widgets."""
        screen = TaskSummaryScreen(task_summary="Test summary")
        widgets = list(screen.compose())
        assert len(widgets) > 0
    
    def test_task_summary_multiline(self):
        """Test TaskSummaryScreen with multiline summary."""
        summary = "Line 1\nLine 2\nLine 3"
        screen = TaskSummaryScreen(task_summary=summary)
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
        screen = HomeScreen()
        assert hasattr(screen, 'action_new_task')
        assert hasattr(screen, 'action_list_tasks')
        assert hasattr(screen, 'action_quit')
    
    def test_home_screen_action_methods_callable(self):
        """Test that action methods are callable."""
        screen = HomeScreen()
        assert callable(screen.action_new_task)
        assert callable(screen.action_list_tasks)
        assert callable(screen.action_quit)
