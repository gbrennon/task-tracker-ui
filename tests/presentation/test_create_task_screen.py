"""Tests for CreateTaskScreen."""

import pytest
from unittest.mock import MagicMock, Mock, AsyncMock, patch
import textual._context as textual_context


@pytest.mark.unit
class TestCreateTaskScreenInit:
    """Test CreateTaskScreen initialization."""
    
    def test_create_task_screen_init(self):
        """Test CreateTaskScreen can be initialized."""
        mock_app = MagicMock()
        mock_app.create_task_service = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
            screen = CreateTaskScreen()
            assert screen is not None
        finally:
            textual_context.active_app.reset(token)
    
    def test_create_task_screen_has_bindings(self):
        """Test CreateTaskScreen has key bindings defined."""
        from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
        assert hasattr(CreateTaskScreen, 'BINDINGS')
        assert len(CreateTaskScreen.BINDINGS) > 0
    
    def test_create_task_screen_compose(self):
        """Test CreateTaskScreen compose creates widgets."""
        from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
        screen = CreateTaskScreen()
        widgets = list(screen.compose())
        assert len(widgets) > 0


@pytest.mark.unit
class TestCreateTaskScreenActions:
    """Test CreateTaskScreen action methods."""
    
    def test_action_cancel(self):
        """Test action_cancel method exists."""
        mock_app = MagicMock()
        mock_app.create_task_service = MagicMock()
        mock_app.pop_screen = Mock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
            screen = CreateTaskScreen()
            screen.action_cancel()
            mock_app.pop_screen.assert_called_once()
        finally:
            textual_context.active_app.reset(token)


@pytest.mark.unit
class TestCreateTaskScreenButtonHandlers:
    """Test CreateTaskScreen button handlers."""
    
    def test_handle_cancel(self):
        """Test handle_cancel method."""
        mock_app = MagicMock()
        mock_app.create_task_service = MagicMock()
        mock_app.pop_screen = Mock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
            screen = CreateTaskScreen()
            screen.handle_cancel()
            mock_app.pop_screen.assert_called_once()
        finally:
            textual_context.active_app.reset(token)
    
    @pytest.mark.asyncio
    async def test_handle_create_missing_task_id(self):
        """Test handle_create with missing task_id."""
        mock_app = MagicMock()
        mock_app.create_task_service = MagicMock()
        mock_app.pop_screen = Mock()
        mock_app.router = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
            screen = CreateTaskScreen()
            
            mock_input_task_id = MagicMock()
            mock_input_task_id.value = ""
            mock_input_stage_uuid = MagicMock()
            mock_input_stage_uuid.value = "stage-uuid"
            mock_error = MagicMock()
            
            def query_side_effect(selector, widget_type=None):
                if selector == "#task_id":
                    return mock_input_task_id
                elif selector == "#stage_uuid":
                    return mock_input_stage_uuid
                elif selector == "#error":
                    return mock_error
            
            screen.query_one = Mock(side_effect=query_side_effect)
            
            await screen.handle_create()
            
            mock_error.update.assert_called_once()
            mock_app.create_task_service.execute.assert_not_called()
        finally:
            textual_context.active_app.reset(token)
    
    @pytest.mark.asyncio
    async def test_handle_create_missing_stage_uuid(self):
        """Test handle_create with missing stage_uuid."""
        mock_app = MagicMock()
        mock_app.create_task_service = MagicMock()
        mock_app.pop_screen = Mock()
        mock_app.router = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
            screen = CreateTaskScreen()
            
            mock_input_task_id = MagicMock()
            mock_input_task_id.value = "task-id"
            mock_input_stage_uuid = MagicMock()
            mock_input_stage_uuid.value = ""
            mock_error = MagicMock()
            
            def query_side_effect(selector, widget_type=None):
                if selector == "#task_id":
                    return mock_input_task_id
                elif selector == "#stage_uuid":
                    return mock_input_stage_uuid
                elif selector == "#error":
                    return mock_error
            
            screen.query_one = Mock(side_effect=query_side_effect)
            
            await screen.handle_create()
            
            mock_error.update.assert_called_once()
            mock_app.create_task_service.execute.assert_not_called()
        finally:
            textual_context.active_app.reset(token)
    
    @pytest.mark.asyncio
    async def test_handle_create_success(self):
        """Test handle_create with valid inputs."""
        mock_app = MagicMock()
        # Make execute an async mock
        mock_app.create_task_service.execute = AsyncMock()
        mock_app.pop_screen = Mock()
        mock_app.router = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
            screen = CreateTaskScreen()
            
            mock_input_task_id = MagicMock()
            mock_input_task_id.value = "task-id"
            mock_input_stage_uuid = MagicMock()
            mock_input_stage_uuid.value = "stage-uuid"
            mock_error = MagicMock()
            
            def query_side_effect(selector, widget_type=None):
                if selector == "#task_id":
                    return mock_input_task_id
                elif selector == "#stage_uuid":
                    return mock_input_stage_uuid
                elif selector == "#error":
                    return mock_error
            
            screen.query_one = Mock(side_effect=query_side_effect)
            
            await screen.handle_create()
            
            mock_app.create_task_service.execute.assert_called_once()
            mock_app.pop_screen.assert_called_once()
            mock_app.router.push_screen.assert_called_once()
        finally:
            textual_context.active_app.reset(token)
    
    @pytest.mark.asyncio
    async def test_handle_create_with_whitespace(self):
        """Test handle_create with whitespace-only inputs."""
        mock_app = MagicMock()
        mock_app.create_task_service = MagicMock()
        mock_app.pop_screen = Mock()
        mock_app.router = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
            screen = CreateTaskScreen()
            
            mock_input_task_id = MagicMock()
            mock_input_task_id.value = "   "
            mock_input_stage_uuid = MagicMock()
            mock_input_stage_uuid.value = "   "
            mock_error = MagicMock()
            
            def query_side_effect(selector, widget_type=None):
                if selector == "#task_id":
                    return mock_input_task_id
                elif selector == "#stage_uuid":
                    return mock_input_stage_uuid
                elif selector == "#error":
                    return mock_error
            
            screen.query_one = Mock(side_effect=query_side_effect)
            
            await screen.handle_create()
            
            mock_error.update.assert_called()
            mock_app.create_task_service.execute.assert_not_called()
        finally:
            textual_context.active_app.reset(token)
