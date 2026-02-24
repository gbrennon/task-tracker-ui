"""Tests for TaskListScreen."""

import pytest
from unittest.mock import MagicMock, Mock, AsyncMock, patch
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
            screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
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
        screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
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
            screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
            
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
            screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
            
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
            screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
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
            screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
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
            screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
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
            screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
            screen.action_back = Mock()
            
            mock_event = MagicMock()
            mock_event.key = "b"
            
            screen.on_key(mock_event)
            screen.action_back.assert_called_once()
        finally:
            textual_context.active_app.reset(token)


@pytest.mark.unit
class TestTaskListScreenRouting:
    """on_task_selected must route to active_task or task_detail based on completion."""

    def _make_screen(self):
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        return TaskListScreen(navigator=MagicMock(), get_all_tasks_service=MagicMock())

    def test_completed_task_routes_to_task_detail(self):
        from task_tracker_tui.presentation.components.task_selected_message import TaskSelected
        from task_tracker_tui.core.models import Task
        screen = self._make_screen()
        task = Task(title="T", description="", task_id="done-1", stage_uuid="s1")
        task.complete()
        msg = TaskSelected(task)
        screen.on_task_selected(msg)
        screen.navigator.navigate_to.assert_called_once_with("task_detail", task_id="done-1")

    def test_active_task_routes_to_active_task_screen(self):
        from task_tracker_tui.presentation.components.task_selected_message import TaskSelected
        from task_tracker_tui.core.models import Task
        screen = self._make_screen()
        task = Task(title="T", description="", task_id="running-1", stage_uuid="s1")
        task.start_timer()
        msg = TaskSelected(task)
        screen.on_task_selected(msg)
        screen.navigator.navigate_to.assert_called_once_with("active_task", task_id="running-1")

    def test_paused_task_routes_to_active_task_screen(self):
        from task_tracker_tui.presentation.components.task_selected_message import TaskSelected
        from task_tracker_tui.core.models import Task
        screen = self._make_screen()
        # Not started, not completed: paused/idle
        task = Task(title="T", description="", task_id="paused-1", stage_uuid="s1")
        msg = TaskSelected(task)
        screen.on_task_selected(msg)
        screen.navigator.navigate_to.assert_called_once_with("active_task", task_id="paused-1")


@pytest.mark.unit
class TestTaskListScreenReload:
    """TaskListScreen must reload tasks when the screen resumes."""

    @pytest.mark.asyncio
    async def test_reload_tasks_calls_service_and_updates_widget(self):
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        from task_tracker_tui.presentation.components.task_list_widget import TaskListWidget
        from unittest.mock import AsyncMock, patch
        mock_service = MagicMock()
        mock_service.execute = AsyncMock(return_value=MagicMock(tasks=["t1", "t2"]))
        screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
        mock_widget = MagicMock(spec=TaskListWidget)
        with patch.object(screen, "query_one", return_value=mock_widget):
            await screen._reload_tasks()
        mock_service.execute.assert_called_once_with()
        mock_widget.update_tasks.assert_called_once_with(["t1", "t2"])

    @pytest.mark.asyncio
    async def test_on_screen_resume_triggers_reload(self):
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        mock_service = MagicMock()
        mock_service.execute = AsyncMock(return_value=MagicMock(tasks=[]))
        screen = TaskListScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)
        screen._reload_tasks = AsyncMock()
        await screen.on_screen_resume()
        screen._reload_tasks.assert_called_once()
