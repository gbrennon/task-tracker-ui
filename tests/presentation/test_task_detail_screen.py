"""Tests for TaskDetailScreen."""

import pytest
from unittest.mock import MagicMock, Mock, patch
import textual._context as textual_context


@pytest.mark.unit
class TestTaskDetailScreenInit:
    """Test TaskDetailScreen initialization."""
    
    def test_task_detail_screen_init(self):
        """Test TaskDetailScreen can be initialized."""
        mock_app = MagicMock()
        mock_app.get_task_service = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-task-id")
            assert screen.task_id == "test-task-id"
        finally:
            textual_context.active_app.reset(token)
    
    def test_task_detail_screen_init_none(self):
        """Test TaskDetailScreen with None task_id."""
        mock_app = MagicMock()
        mock_app.get_task_service = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer)
            assert screen.task_id is None
        finally:
            textual_context.active_app.reset(token)
    
    def test_task_detail_screen_has_bindings(self):
        """Test TaskDetailScreen has key bindings defined."""
        from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
        assert hasattr(TaskDetailScreen, 'BINDINGS')
        assert len(TaskDetailScreen.BINDINGS) > 0
    
    def test_task_detail_screen_compose(self):
        """Test TaskDetailScreen compose creates widgets."""
        from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
        mock_get_task = MagicMock()
        mock_toggle_timer = MagicMock()
        screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-task-id")
        widgets = list(screen.compose())
        assert len(widgets) > 0


@pytest.mark.unit
class TestTaskDetailScreenActions:
    """Test TaskDetailScreen action methods."""
    
    def test_action_scroll_down(self):
        """Test action_scroll_down method exists."""
        mock_app = MagicMock()
        mock_app.get_task_service = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-id")
            
            # action_scroll_down is inherited from Screen, just verify it's callable
            assert hasattr(screen, 'action_scroll_down')
            assert callable(getattr(screen, 'action_scroll_down'))
        finally:
            textual_context.active_app.reset(token)
    
    def test_action_scroll_up(self):
        """Test action_scroll_up method exists."""
        mock_app = MagicMock()
        mock_app.get_task_service = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-id")
            
            # action_scroll_up is inherited from Screen, just verify it's callable
            assert hasattr(screen, 'action_scroll_up')
            assert callable(getattr(screen, 'action_scroll_up'))
        finally:
            textual_context.active_app.reset(token)
    
    def test_action_h_focus_previous(self):
        """Test action_h calls focus_previous."""
        mock_app = MagicMock()
        mock_app.get_task_service = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-id")
            screen.focus_previous = Mock()
            
            screen.action_h()
            screen.focus_previous.assert_called_once()
        finally:
            textual_context.active_app.reset(token)
    
    def test_action_l_focus_next(self):
        """Test action_l calls focus_next."""
        mock_app = MagicMock()
        mock_app.get_task_service = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-id")
            screen.focus_next = Mock()
            
            screen.action_l()
            screen.focus_next.assert_called_once()
        finally:
            textual_context.active_app.reset(token)


@pytest.mark.unit
class TestTaskDetailScreenUpdateDisplay:
    """Test TaskDetailScreen update_display method."""
    
    def test_update_display_task_not_found(self):
        """Test update_display when task is not found."""
        mock_app = MagicMock()
        mock_response = MagicMock()
        mock_response.task = None
        mock_app.get_task_service = MagicMock()
        mock_app.get_task_service.get_task = Mock(return_value=mock_response)
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_get_task.get_task = Mock(return_value=mock_response)
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-id")
            screen.query_one = Mock()
            
            screen.update_display()
        finally:
            textual_context.active_app.reset(token)
    
    def test_update_display_task_completed(self):
        """Test update_display when task is completed."""
        mock_app = MagicMock()
        mock_task = MagicMock()
        mock_task.is_completed.return_value = True
        mock_task.task_id = "test-id"
        mock_task.stage_uuid = "stage-uuid"
        mock_task.created_at = MagicMock()
        mock_task.created_at.strftime.return_value = "2024-01-01 10:00:00"
        mock_task.timer.is_running = False
        mock_task.timer.format_elapsed.return_value = "10"
        mock_task.completed_at = MagicMock()
        mock_task.completed_at.strftime.return_value = "2024-01-01 10:10:00"
        mock_task.notes = "Test notes"
        
        mock_response = MagicMock()
        mock_response.task = mock_task
        mock_app.get_task_service = MagicMock()
        mock_app.get_task_service.get_task = Mock(return_value=mock_response)
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_get_task.get_task = Mock(return_value=mock_response)
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-id")
            screen.query_one = Mock()
            
            screen.update_display()
        finally:
            textual_context.active_app.reset(token)
    
    def test_update_display_task_running(self):
        """Test update_display when task timer is running."""
        mock_app = MagicMock()
        mock_task = MagicMock()
        mock_task.is_completed.return_value = False
        mock_task.task_id = "test-id"
        mock_task.stage_uuid = "stage-uuid"
        mock_task.created_at = MagicMock()
        mock_task.created_at.strftime.return_value = "2024-01-01 10:00:00"
        mock_task.timer.is_running = True
        mock_task.timer.format_elapsed.return_value = "15"
        mock_task.completed_at = None
        mock_task.notes = ""
        
        mock_response = MagicMock()
        mock_response.task = mock_task
        mock_app.get_task_service = MagicMock()
        mock_app.get_task_service.get_task = Mock(return_value=mock_response)
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_get_task.get_task = Mock(return_value=mock_response)
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-id")
            screen.query_one = Mock()
            
            screen.update_display()
        finally:
            textual_context.active_app.reset(token)
    
    def test_update_display_task_paused(self):
        """Test update_display when task timer is paused."""
        mock_app = MagicMock()
        mock_task = MagicMock()
        mock_task.is_completed.return_value = False
        mock_task.task_id = "test-id"
        mock_task.stage_uuid = "stage-uuid"
        mock_task.created_at = MagicMock()
        mock_task.created_at.strftime.return_value = "2024-01-01 10:00:00"
        mock_task.timer.is_running = False
        mock_task.timer.format_elapsed.return_value = "5"
        mock_task.completed_at = None
        mock_task.notes = ""
        
        mock_response = MagicMock()
        mock_response.task = mock_task
        mock_app.get_task_service = MagicMock()
        mock_app.get_task_service.get_task = Mock(return_value=mock_response)
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
            mock_get_task = MagicMock()
            mock_get_task.get_task = Mock(return_value=mock_response)
            mock_toggle_timer = MagicMock()
            screen = TaskDetailScreen(mock_get_task, mock_toggle_timer, task_id="test-id")
            screen.query_one = Mock()
            
            screen.update_display()
        finally:
            textual_context.active_app.reset(token)
