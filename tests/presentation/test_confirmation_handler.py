"""Tests for ConfirmationHandler."""

import pytest
from unittest.mock import AsyncMock, Mock

from task_tracker_tui.presentation.handlers.confirmation_handler import (
    ConfirmationHandler,
)
from task_tracker_tui.presentation.handlers.models import (
    PauseResumeRequest,
    PauseResumeResponse,
    QuitConfirmationRequest,
    QuitConfirmationResponse,
    GenericConfirmationRequest,
    GenericConfirmationResponse,
)
from task_tracker_tui.presentation.services import ScreenMessengerService


@pytest.fixture
def mock_messenger_port():
    """Create mock messenger port that implements ScreenMessengerPort."""
    mock = Mock()
    mock.post_message = Mock(return_value=True)
    return mock


@pytest.fixture
def screen_messenger_service(mock_messenger_port):
    """Create ScreenMessengerService with mocked messenger port."""
    return ScreenMessengerService(mock_messenger_port)


@pytest.fixture
def mock_toggle_service():
    """Create mock toggle service."""
    service = AsyncMock()
    service.execute = AsyncMock()
    return service


@pytest.fixture
def confirmation_handler(screen_messenger_service, mock_toggle_service):
    """Create ConfirmationHandler with mocks."""
    return ConfirmationHandler(
        screen_messenger_service=screen_messenger_service,
        toggle_service=mock_toggle_service,
    )


@pytest.fixture
def confirmation_handler_no_service(screen_messenger_service):
    """Create ConfirmationHandler without toggle service."""
    return ConfirmationHandler(screen_messenger_service=screen_messenger_service)



class TestConfirmationHandlerInit:
    """Test ConfirmationHandler initialization."""

    def test_init_with_dependencies(self, screen_messenger_service, mock_toggle_service):
        """Test initialization with all dependencies."""
        handler = ConfirmationHandler(
            screen_messenger_service=screen_messenger_service,
            toggle_service=mock_toggle_service,
        )
        assert handler.screen_messenger_service is screen_messenger_service
        assert handler.toggle_service is mock_toggle_service

    def test_init_without_optional_service(self, screen_messenger_service):
        """Test initialization without optional toggle service."""
        handler = ConfirmationHandler(screen_messenger_service=screen_messenger_service)
        assert handler.screen_messenger_service is screen_messenger_service
        assert handler.toggle_service is None


class TestConfirmationHandlerPauseResume:
    """Test pause/resume request handling."""

    @pytest.mark.asyncio
    async def test_handle_pause_request(self, confirmation_handler, mock_messenger_port):
        """Test handling pause resume request when task is running."""
        request = PauseResumeRequest(
            task_id="task-1",
            is_running=True,
            on_success=Mock(),
        )

        response = await confirmation_handler.handle(request)

        assert isinstance(response, PauseResumeResponse)
        assert response.success is True
        mock_messenger_port.post_message.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_resume_request(self, confirmation_handler, mock_messenger_port):
        """Test handling pause resume request when task is paused."""
        request = PauseResumeRequest(
            task_id="task-1",
            is_running=False,
            on_success=Mock(),
        )

        response = await confirmation_handler.handle(request)

        assert isinstance(response, PauseResumeResponse)
        assert response.success is True
        mock_messenger_port.post_message.assert_called_once()

    @pytest.mark.asyncio
    async def test_pause_resume_requires_toggle_service(
        self, confirmation_handler_no_service
    ):
        """Test that pause/resume raises error without toggle service."""
        request = PauseResumeRequest(
            task_id="task-1",
            is_running=True,
            on_success=Mock(),
        )

        with pytest.raises(TypeError, match="toggle_service"):
            await confirmation_handler_no_service.handle(request)

    @pytest.mark.asyncio
    async def test_pause_message_text(self, confirmation_handler, mock_messenger_port):
        """Test pause confirmation is created with correct action text."""
        request = PauseResumeRequest(
            task_id="task-1",
            is_running=True,
            on_success=Mock(),
        )

        await confirmation_handler.handle(request)

        # Verify post_message was called with a PushScreen message
        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        # The message should be PushScreen with a CommonConfirm screen
        assert hasattr(message, 'screen')
        screen = message.screen
        assert "Pause" in screen.message

    @pytest.mark.asyncio
    async def test_resume_message_text(self, confirmation_handler, mock_messenger_port):
        """Test resume confirmation is created with correct action text."""
        request = PauseResumeRequest(
            task_id="task-1",
            is_running=False,
            on_success=Mock(),
        )

        await confirmation_handler.handle(request)

        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        screen = message.screen
        assert "Resume" in screen.message


class TestConfirmationHandlerQuit:
    """Test quit confirmation request handling."""

    @pytest.mark.asyncio
    async def test_handle_quit_confirmation(self, confirmation_handler, mock_messenger_port):
        """Test handling quit confirmation request."""
        callback = Mock()
        request = QuitConfirmationRequest(on_confirm=callback)

        response = await confirmation_handler.handle(request)

        assert isinstance(response, QuitConfirmationResponse)
        assert response.success is True
        mock_messenger_port.post_message.assert_called_once()

    @pytest.mark.asyncio
    async def test_quit_message_shown(self, confirmation_handler, mock_messenger_port):
        """Test quit confirmation displays correct message."""
        callback = Mock()
        request = QuitConfirmationRequest(on_confirm=callback)

        await confirmation_handler.handle(request)

        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        screen = message.screen
        assert "quit" in screen.message.lower()


class TestConfirmationHandlerGeneric:
    """Test generic confirmation request handling."""

    @pytest.mark.asyncio
    async def test_handle_generic_confirmation(self, confirmation_handler, mock_messenger_port):
        """Test handling generic confirmation request."""
        callback = Mock()
        request = GenericConfirmationRequest(
            message="This cannot be undone.",
            on_confirm=callback,
        )

        response = await confirmation_handler.handle(request)

        assert isinstance(response, GenericConfirmationResponse)
        assert response.success is True
        mock_messenger_port.post_message.assert_called_once()

    @pytest.mark.asyncio
    async def test_generic_message_text(self, confirmation_handler, mock_messenger_port):
        """Test generic confirmation uses provided message text."""
        callback = Mock()
        custom_message = "Delete this forever?"
        request = GenericConfirmationRequest(
            message=custom_message,
            on_confirm=callback,
        )

        await confirmation_handler.handle(request)

        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        screen = message.screen
        assert hasattr(screen, "message")
        assert custom_message == screen.message

    @pytest.mark.asyncio
    async def test_generic_with_optional_cancel(self, confirmation_handler, mock_messenger_port):
        """Test generic confirmation with optional cancel callback."""
        on_confirm = Mock()
        on_cancel = Mock()
        request = GenericConfirmationRequest(
            message="Are you sure?",
            on_confirm=on_confirm,
            on_cancel=on_cancel,
        )

        response = await confirmation_handler.handle(request)

        assert isinstance(response, GenericConfirmationResponse)
        assert response.success is True
        mock_messenger_port.post_message.assert_called_once()


class TestConfirmationHandlerErrors:
    """Test error handling."""

    @pytest.mark.asyncio
    async def test_unsupported_request_type(self, confirmation_handler):
        """Test handling unsupported request type raises ValueError."""
        invalid_request = {"type": "invalid"}

        with pytest.raises(ValueError, match="Unsupported request type"):
            await confirmation_handler.handle(invalid_request)

    @pytest.mark.asyncio
    async def test_none_request(self, confirmation_handler):
        """Test handling None request raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported request type"):
            await confirmation_handler.handle(None)


class TestConfirmationHandlerIntegration:
    """Test integration with callbacks and services."""

    @pytest.mark.asyncio
    async def test_on_success_callback_provided(self, confirmation_handler, mock_messenger_port):
        """Test that on_success callback is captured."""
        callback = Mock()
        request = PauseResumeRequest(
            task_id="task-1",
            is_running=True,
            on_success=callback,
        )

        await confirmation_handler.handle(request)

        # Verify the modal was created with the callback
        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        screen = message.screen
        # Callback should be passed to the modal's on_confirm
        assert hasattr(screen, "on_confirm")

    @pytest.mark.asyncio
    async def test_quit_confirmation_passes_callback(self, confirmation_handler, mock_messenger_port):
        """Test quit confirmation passes callback to modal."""
        callback = Mock()
        request = QuitConfirmationRequest(on_confirm=callback)

        await confirmation_handler.handle(request)

        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        screen = message.screen
        assert hasattr(screen, "on_confirm")


class TestConfirmationHandlerConvenienceMethods:
    """Test backward-compatible convenience methods for screens."""

    @pytest.mark.asyncio
    async def test_confirm_pause_resume_with_service(self, confirmation_handler, mock_toggle_service, mock_messenger_port):
        """Test convenience method for pause/resume confirmation."""
        on_success = AsyncMock()
        
        response = await confirmation_handler.confirm_pause_resume(
            toggle_service=mock_toggle_service,
            task_id="task-1",
            is_running=True,
            on_success=on_success,
        )

        assert isinstance(response, PauseResumeResponse)
        assert response.success is True
        mock_messenger_port.post_message.assert_called_once()

    @pytest.mark.asyncio
    async def test_confirm_pause_resume_without_service(self, confirmation_handler_no_service, mock_toggle_service):
        """Test convenience method injects toggle service for the request."""
        on_success = AsyncMock()
        
        response = await confirmation_handler_no_service.confirm_pause_resume(
            toggle_service=mock_toggle_service,
            task_id="task-1",
            is_running=True,
            on_success=on_success,
        )

        assert isinstance(response, PauseResumeResponse)
        assert response.success is True

    @pytest.mark.asyncio
    async def test_confirm_quit(self, confirmation_handler, mock_messenger_port):
        """Test convenience method for quit confirmation."""
        on_confirm = AsyncMock()
        
        response = await confirmation_handler.confirm_quit(on_confirm=on_confirm)

        assert isinstance(response, QuitConfirmationResponse)
        assert response.success is True
        mock_messenger_port.post_message.assert_called_once()

    @pytest.mark.asyncio
    async def test_confirm_quit_without_callback(self, confirmation_handler, mock_messenger_port):
        """Test quit confirmation without callback."""
        response = await confirmation_handler.confirm_quit()

        assert isinstance(response, QuitConfirmationResponse)
        assert response.success is True
        mock_messenger_port.post_message.assert_called_once()
