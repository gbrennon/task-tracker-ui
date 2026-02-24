"""Tests for TaskListScreen."""

import pytest
from unittest.mock import MagicMock, Mock, patch
import textual._context as textual_context


@pytest.mark.unit
class TestTaskListScreenInit:
    """Test TaskListScreen initialization."""
    
    def test_task_list_screen_init(self):
        """Test TaskListScreen can be initialized."""
        # Use context variable directly
        mock_app = MagicMock()
        mock_app.get_all_tasks_service = MagicMock()
        mock_app.get_all_tasks_service.execute.return_value = MagicMock(tasks=[])
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
            mock_service = MagicMock()
            screen = TaskListScreen(get_all_tasks_service=mock_service)
            assert screen is not None
        finally:
            textual_context.active_app.reset(token)
    
    def test_task_list_screen_has_bindings(self):
        """Test TaskListScreen has key bindings defined."""
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        assert hasattr(TaskListScreen, 'BINDINGS')
        assert len(TaskListScreen.BINDINGS) > 0
    
    def test_task_list_screen_compose(self):
        """Test TaskListScreen compose creates widgets."""
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        mock_service = MagicMock()
        screen = TaskListScreen(get_all_tasks_service=mock_service)
        widgets = list(screen.compose())
        assert len(widgets) > 0


@pytest.mark.unit
class TestTaskListScreenActions:
    """Test TaskListScreen action methods."""
    
    def test_action_cursor_down(self):
        """Test action_cursor_down method exists and is callable."""
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        
        mock_app = MagicMock()
        mock_app.get_all_tasks_service = MagicMock()
        mock_app.get_all_tasks_service.execute.return_value = MagicMock(tasks=[])
        token = textual_context.active_app.set(mock_app)
        try:
            mock_service = MagicMock()
            screen = TaskListScreen(get_all_tasks_service=mock_service)
            
            mock_widget = MagicMock()
            with patch.object(screen, 'query_one', return_value=mock_widget):
                screen.action_cursor_down()
            
            mock_widget.action_cursor_down.assert_called_once()
        finally:
            textual_context.active_app.reset(token)
    
    def test_action_cursor_up(self):
        """Test action_cursor_up method exists and is callable."""
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        
        mock_app = MagicMock()
        mock_app.get_all_tasks_service = MagicMock()
        mock_app.get_all_tasks_service.execute.return_value = MagicMock(tasks=[])
        token = textual_context.active_app.set(mock_app)
        try:
            mock_service = MagicMock()
            screen = TaskListScreen(get_all_tasks_service=mock_service)
            
            mock_widget = MagicMock()
            with patch.object(screen, 'query_one', return_value=mock_widget):
                screen.action_cursor_up()
            
            mock_widget.action_cursor_up.assert_called_once()
        finally:
            textual_context.active_app.reset(token)
    
    def test_action_select_no_tasks(self):
        """Test action_select delegates to widget."""
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        from task_tracker_tui.presentation.components.task_list_widget import TaskListWidget
        
        mock_app = MagicMock()
        mock_app.get_all_tasks_service = MagicMock()
        mock_app.get_all_tasks_service.execute.return_value = MagicMock(tasks=[])
        token = textual_context.active_app.set(mock_app)
        try:
            mock_service = MagicMock()
            screen = TaskListScreen(get_all_tasks_service=mock_service)
            mock_widget = MagicMock(spec=TaskListWidget)
            
            with patch.object(screen, 'query_one', return_value=mock_widget):
                screen.action_select()
                mock_widget.action_select.assert_called_once()
        finally:
            textual_context.active_app.reset(token)
    
    def test_action_select_empty_tasks(self):
        """Test action_select with empty tasks list."""
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        from task_tracker_tui.presentation.components.task_list_widget import TaskListWidget
        
        mock_app = MagicMock()
        mock_app.get_all_tasks_service = MagicMock()
        mock_app.get_all_tasks_service.execute.return_value = MagicMock(tasks=[])
        token = textual_context.active_app.set(mock_app)
        try:
            mock_service = MagicMock()
            screen = TaskListScreen(get_all_tasks_service=mock_service)
            mock_widget = MagicMock(spec=TaskListWidget)
            
            with patch.object(screen, 'query_one', return_value=mock_widget):
                screen.action_select()
                mock_widget.action_select.assert_called_once()
        finally:
            textual_context.active_app.reset(token)


@pytest.mark.unit
class TestTaskListScreenKeyEvents:
    """Test TaskListScreen key event handling."""
    
    def test_on_key_enter(self):
        """Test on_key handles enter key."""
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        
        mock_app = MagicMock()
        mock_app.get_all_tasks_service = MagicMock()
        mock_app.get_all_tasks_service.execute.return_value = MagicMock(tasks=[])
        token = textual_context.active_app.set(mock_app)
        try:
            mock_service = MagicMock()
            screen = TaskListScreen(get_all_tasks_service=mock_service)
            screen.action_select = Mock()
            
            mock_event = MagicMock()
            mock_event.key = "enter"
            
            screen.on_key(mock_event)
            screen.action_select.assert_called_once()
        finally:
            textual_context.active_app.reset(token)
    
    def test_on_key_b(self):
        """Test on_key handles b key."""
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        
        mock_app = MagicMock()
        mock_app.get_all_tasks_service = MagicMock()
        mock_app.get_all_tasks_service.execute.return_value = MagicMock(tasks=[])
        token = textual_context.active_app.set(mock_app)
        try:
            mock_service = MagicMock()
            screen = TaskListScreen(get_all_tasks_service=mock_service)
            screen.action_back = Mock()
            
            mock_event = MagicMock()
            mock_event.key = "b"
            
            screen.on_key(mock_event)
            screen.action_back.assert_called_once()
        finally:
            textual_context.active_app.reset(token)
