"""Tests for ScreenMessengerService."""

import pytest
from unittest.mock import Mock
from textual.app import Screen

from task_tracker_tui.presentation.services import ScreenMessengerService
from task_tracker_tui.presentation.messages import (
    NavigateTo,
    PopScreen,
    PushScreen,
    ExitApp,
)


@pytest.fixture
def mock_messenger_port():
    """Create mock messenger port."""
    mock = Mock()
    mock.post_message = Mock(return_value=True)
    return mock


@pytest.fixture
def screen_messenger_service(mock_messenger_port):
    """Create ScreenMessengerService with mocked messenger port."""
    return ScreenMessengerService(mock_messenger_port)


class TestScreenMessengerNavigateTo:
    """Test navigate_to method."""

    def test_navigate_to_creates_navigate_message(self, screen_messenger_service, mock_messenger_port):
        """Test that navigate_to posts NavigateTo message."""
        screen_messenger_service.navigate_to("home")

        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        assert isinstance(message, NavigateTo)
        assert message.screen_name == "home"

    def test_navigate_to_with_kwargs(self, screen_messenger_service, mock_messenger_port):
        """Test navigate_to passes keyword arguments."""
        screen_messenger_service.navigate_to("task_detail", task_id="task-123")

        message = mock_messenger_port.post_message.call_args[0][0]
        assert message.screen_name == "task_detail"
        assert message.kwargs == {"task_id": "task-123"}

    def test_navigate_to_multiple_kwargs(self, screen_messenger_service, mock_messenger_port):
        """Test navigate_to with multiple keyword arguments."""
        screen_messenger_service.navigate_to("search", query="test", limit=10)

        message = mock_messenger_port.post_message.call_args[0][0]
        assert message.kwargs == {"query": "test", "limit": 10}

    def test_navigate_to_no_kwargs(self, screen_messenger_service, mock_messenger_port):
        """Test navigate_to with empty kwargs dictionary."""
        screen_messenger_service.navigate_to("home")

        message = mock_messenger_port.post_message.call_args[0][0]
        assert message.kwargs == {}


class TestScreenMessengerPushModal:
    """Test push_modal method."""

    def test_push_modal_creates_push_screen_message(self, screen_messenger_service, mock_messenger_port):
        """Test that push_modal posts PushScreen message."""
        modal_screen = Mock()
        screen_messenger_service.push_modal(modal_screen)

        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        assert isinstance(message, PushScreen)
        assert message.screen is modal_screen

    def test_push_modal_with_different_screen_types(self, screen_messenger_service, mock_messenger_port):
        """Test pushing different screen types."""
        screen1 = Mock()
        screen2 = Mock()

        screen_messenger_service.push_modal(screen1)
        screen_messenger_service.push_modal(screen2)

        assert mock_messenger_port.post_message.call_count == 2
        message1 = mock_messenger_port.post_message.call_args_list[0][0][0]
        message2 = mock_messenger_port.post_message.call_args_list[1][0][0]
        assert message1.screen is screen1
        assert message2.screen is screen2

    def test_push_modal_message_structure(self, screen_messenger_service, mock_messenger_port):
        """Test that PushScreen message has correct attributes."""
        modal = Mock()
        screen_messenger_service.push_modal(modal)

        message = mock_messenger_port.post_message.call_args[0][0]
        assert hasattr(message, "screen")
        assert message.screen is modal


class TestScreenMessengerPopCurrentScreen:
    """Test pop_current_screen method."""

    def test_pop_current_screen_creates_pop_message(self, screen_messenger_service, mock_messenger_port):
        """Test that pop_current_screen posts PopScreen message."""
        screen_messenger_service.pop_current_screen()

        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        assert isinstance(message, PopScreen)

    def test_pop_current_screen_multiple_calls(self, screen_messenger_service, mock_messenger_port):
        """Test multiple pop calls."""
        screen_messenger_service.pop_current_screen()
        screen_messenger_service.pop_current_screen()

        assert mock_messenger_port.post_message.call_count == 2
        messages = [call[0][0] for call in mock_messenger_port.post_message.call_args_list]
        assert all(isinstance(m, PopScreen) for m in messages)


class TestScreenMessengerExitApplication:
    """Test exit_application method."""

    def test_exit_application_creates_exit_message(self, screen_messenger_service, mock_messenger_port):
        """Test that exit_application posts ExitApp message."""
        screen_messenger_service.exit_application()

        mock_messenger_port.post_message.assert_called_once()
        message = mock_messenger_port.post_message.call_args[0][0]
        assert isinstance(message, ExitApp)

    def test_exit_application_single_message(self, screen_messenger_service, mock_messenger_port):
        """Test that only one exit message is posted."""
        screen_messenger_service.exit_application()

        assert mock_messenger_port.post_message.call_count == 1
        # Calling again posts another
        screen_messenger_service.exit_application()
        assert mock_messenger_port.post_message.call_count == 2


class TestScreenMessengerIntegration:
    """Test combining multiple ScreenMessenger methods."""

    def test_sequence_navigate_then_push(self, screen_messenger_service, mock_messenger_port):
        """Test navigation followed by modal push."""
        modal = Mock()
        screen_messenger_service.navigate_to("home")
        screen_messenger_service.push_modal(modal)

        assert mock_messenger_port.post_message.call_count == 2
        messages = [call[0][0] for call in mock_messenger_port.post_message.call_args_list]
        assert isinstance(messages[0], NavigateTo)
        assert isinstance(messages[1], PushScreen)

    def test_sequence_push_then_pop(self, screen_messenger_service, mock_messenger_port):
        """Test modal push followed by pop."""
        modal = Mock()
        screen_messenger_service.push_modal(modal)
        screen_messenger_service.pop_current_screen()

        assert mock_messenger_port.post_message.call_count == 2
        messages = [call[0][0] for call in mock_messenger_port.post_message.call_args_list]
        assert isinstance(messages[0], PushScreen)
        assert isinstance(messages[1], PopScreen)

    def test_sequence_multiple_navigations(self, screen_messenger_service, mock_messenger_port):
        """Test multiple navigations in sequence."""
        screen_messenger_service.navigate_to("screen1")
        screen_messenger_service.navigate_to("screen2", param="value")
        screen_messenger_service.navigate_to("screen3")

        assert mock_messenger_port.post_message.call_count == 3
        messages = [call[0][0] for call in mock_messenger_port.post_message.call_args_list]
        assert all(isinstance(m, NavigateTo) for m in messages)
        assert messages[0].screen_name == "screen1"
        assert messages[1].screen_name == "screen2"
        assert messages[2].screen_name == "screen3"

    def test_complex_workflow(self, screen_messenger_service, mock_messenger_port):
        """Test complex workflow with mixed operations."""
        modal1 = Mock()
        modal2 = Mock()

        screen_messenger_service.push_modal(modal1)
        screen_messenger_service.navigate_to("home")
        screen_messenger_service.push_modal(modal2)
        screen_messenger_service.pop_current_screen()
        screen_messenger_service.navigate_to("tasks")
        screen_messenger_service.exit_application()

        assert mock_messenger_port.post_message.call_count == 6
        messages = [call[0][0] for call in mock_messenger_port.post_message.call_args_list]
        types = [type(m) for m in messages]
        assert types == [
            PushScreen,
            NavigateTo,
            PushScreen,
            PopScreen,
            NavigateTo,
            ExitApp,
        ]


class TestScreenMessengerReturnValue:
    """Test return values of service methods."""

    def test_navigate_to_return_value(self, screen_messenger_service):
        """Test navigate_to returns None."""
        result = screen_messenger_service.navigate_to("home")
        assert result is None

    def test_push_modal_return_value(self, screen_messenger_service):
        """Test push_modal returns None."""
        result = screen_messenger_service.push_modal(Mock())
        assert result is None

    def test_pop_current_screen_return_value(self, screen_messenger_service):
        """Test pop_current_screen returns None."""
        result = screen_messenger_service.pop_current_screen()
        assert result is None

    def test_exit_application_return_value(self, screen_messenger_service):
        """Test exit_application returns None."""
        result = screen_messenger_service.exit_application()
        assert result is None


class TestScreenMessengerEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_navigate_to_empty_screen_name(self, screen_messenger_service, mock_messenger_port):
        """Test navigate_to with empty screen name."""
        screen_messenger_service.navigate_to("")

        message = mock_messenger_port.post_message.call_args[0][0]
        assert message.screen_name == ""

    def test_navigate_to_special_characters(self, screen_messenger_service, mock_messenger_port):
        """Test navigate_to with special characters in screen name."""
        screen_messenger_service.navigate_to("task_detail_v2.0")

        message = mock_messenger_port.post_message.call_args[0][0]
        assert message.screen_name == "task_detail_v2.0"

    def test_push_modal_with_mock_screen(self, screen_messenger_service, mock_messenger_port):
        """Test push_modal accepts any screen-like object."""
        mock_screen = Mock()
        screen_messenger_service.push_modal(mock_screen)

        message = mock_messenger_port.post_message.call_args[0][0]
        assert message.screen is mock_screen
