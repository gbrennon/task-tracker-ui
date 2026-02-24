"""Integration tests for presentation layer components."""

import pytest
from unittest.mock import MagicMock, Mock

from task_tracker_tui.presentation.components.task_action_bar import TaskActionBar
from task_tracker_tui.presentation.components.task_timer_widget import TaskTimerWidget
from task_tracker_tui.presentation.components.common_confirm import CommonConfirm
from task_tracker_tui.presentation.components.confirm_dialog import ConfirmDialog
from task_tracker_tui.presentation.router import Router, ScreenName
from task_tracker_tui.presentation.screens.home_screen import HomeScreen
from task_tracker_tui.presentation.screens.task_summary_screen import TaskSummaryScreen
from task_tracker_tui.presentation.screens.confirmation_screen import ConfirmationScreen


@pytest.mark.unit
class TestComponentIntegration:
    """Tests for component integration."""
    
    def test_task_action_bar_with_all_callbacks(self):
        """Test TaskActionBar with complete callback setup."""
        callbacks = {
            'pause': MagicMock(),
            'complete': MagicMock(),
            'back': MagicMock(),
        }
        
        bar = TaskActionBar(
            task_id="integration-test",
            on_pause_resume=callbacks['pause'],
            on_complete=callbacks['complete'],
            on_back=callbacks['back'],
            id="test-bar"
        )
        
        assert bar.task_id == "integration-test"
        assert bar.on_pause_resume is callbacks['pause']
        assert bar.on_complete is callbacks['complete']
        assert bar.on_back is callbacks['back']
    
    def test_timer_widget_initialization_variants(self):
        """Test TaskTimerWidget with various initialization patterns."""
        # Default
        w1 = TaskTimerWidget()
        assert w1.task_id is None
        
        # With task_id
        mock_service = MagicMock()
        w2 = TaskTimerWidget(task_id="task-1", get_task_service=mock_service)
        assert w2.task_id == "task-1"
        
        # With ID
        w3 = TaskTimerWidget(task_id="task-2", get_task_service=mock_service, id="timer-widget")
        assert w3.task_id == "task-2"
    
    def test_confirm_dialog_compose_consistency(self):
        """Test ConfirmDialog compose produces consistent results."""
        dialog = ConfirmDialog(message="Test message")
        widgets1 = list(dialog.compose())
        # Compose should be repeatable
        widgets2 = list(dialog.compose())
        
        assert len(widgets1) > 0
        assert len(widgets2) > 0
    
    def test_common_confirm_dismiss_function(self):
        """Test CommonConfirm dismiss function logic."""
        custom_dismiss = MagicMock()
        dialog = CommonConfirm(
            message="Test",
            dismiss_fn=custom_dismiss
        )
        
        assert dialog._dismiss_fn is custom_dismiss
        assert dialog._dismiss_fn == custom_dismiss
    
    def test_common_confirm_default_dismiss(self):
        """Test CommonConfirm uses default dismiss when not provided."""
        dialog = CommonConfirm(message="Test")
        assert dialog._dismiss_fn is not None
        # Should be the bound method 'dismiss'
        assert hasattr(dialog, 'dismiss')


@pytest.mark.unit  
class TestRouterScreenManagement:
    """Tests for router screen management."""
    
    def test_router_screen_registry_management(self):
        """Test router can manage screen registry."""
        app = MagicMock()
        router = Router(app, MagicMock())
        
        screen_class = MagicMock()
        router.register_screen(ScreenName.HOME, screen_class)
        router.register_screen(ScreenName.CREATE_TASK, MagicMock())
        router.register_screen(ScreenName.TASK_LIST, MagicMock())
        
        assert len(router._screen_registry) == 3
        assert ScreenName.HOME in router._screen_registry
        assert ScreenName.CREATE_TASK in router._screen_registry
        assert ScreenName.TASK_LIST in router._screen_registry
    
    def test_router_error_handling(self):
        """Test router error handling for unknown screens."""
        app = MagicMock()
        router = Router(app, MagicMock())
        
        # Should raise for unknown screen
        with pytest.raises(ValueError):
            router.navigate_to(ScreenName.HOME)
        
        with pytest.raises(ValueError):
            router.switch_screen(ScreenName.ACTIVE_TASK)


@pytest.mark.unit
class TestScreenInitialization:
    """Tests for screen initialization."""
    
    def test_home_screen_initialization(self):
        """Test HomeScreen can be initialized."""
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())
        assert screen is not None
        assert hasattr(screen, 'compose')
    
    def test_task_summary_screen_with_content(self):
        """Test TaskSummaryScreen with various content."""
        summaries = [
            "Simple summary",
            "Multi-line\nsummary\ntext",
            "Summary with special chars: !@#$%^&*()",
            "",
        ]
        
        for summary in summaries:
            screen = TaskSummaryScreen(navigator=MagicMock(), task_summary=summary)
            assert screen.task_summary == summary
    
    def test_confirmation_screen_callback_variants(self):
        """Test ConfirmationScreen with various callback combinations."""
        # Only on_confirm
        s1 = ConfirmationScreen(
            message="Confirm?",
            on_confirm=MagicMock()
        )
        assert s1.on_cancel is None
        
        # Both callbacks
        s2 = ConfirmationScreen(
            message="Confirm?",
            on_confirm=MagicMock(),
            on_cancel=MagicMock()
        )
        assert s2.on_confirm is not None
        assert s2.on_cancel is not None
        
        # No callbacks
        s3 = ConfirmationScreen(message="Confirm?", on_confirm=None)
        assert s3.on_confirm is None
