"""Tests for FormHandler."""

import pytest
from unittest.mock import AsyncMock, Mock
from textual.widgets import Static

from task_tracker_tui.presentation.handlers.form_handler import FormHandler
from task_tracker_tui.presentation.handlers.models import (
    FormValidationRequest,
    FormValidationResponse,
)
from task_tracker_tui.presentation.services import ErrorDisplayService


@pytest.fixture
def error_display_service():
    """Create ErrorDisplayService for testing."""
    return ErrorDisplayService()


@pytest.fixture
def form_handler(error_display_service):
    """Create FormHandler instance for testing."""
    return ConcreteFormHandler(error_display_service=error_display_service)


@pytest.fixture
def mock_error_widget():
    """Create mock Static widget for error display."""
    widget = Mock(spec=Static)
    widget.update = Mock()
    return widget


class ConcreteFormHandler(FormHandler):
    """Concrete implementation of FormHandler for testing."""

    def validate_inputs(self, inputs: dict) -> tuple[bool, str]:
        """Validate that 'name' field is not empty."""
        if "name" not in inputs or not inputs["name"].strip():
            return False, "Name is required"
        if len(inputs["name"]) < 3:
            return False, "Name must be at least 3 characters"
        return True, ""


class TestFormHandlerInit:
    """Test FormHandler initialization."""

    def test_init_with_error_display_service(self, error_display_service):
        """Test initialization with error display service."""
        handler = ConcreteFormHandler(error_display_service=error_display_service)
        assert handler.error_display_service is error_display_service


class TestFormHandlerValidation:
    """Test form validation logic."""

    @pytest.mark.asyncio
    async def test_valid_inputs(self, form_handler):
        """Test validation of valid inputs."""
        request = FormValidationRequest(inputs={"name": "John Doe"})

        response = await form_handler.handle(request)

        assert isinstance(response, FormValidationResponse)
        assert response.is_valid is True
        assert response.error_message == ""

    @pytest.mark.asyncio
    async def test_empty_name_validation(self, form_handler):
        """Test validation fails for empty name."""
        request = FormValidationRequest(inputs={"name": ""})

        response = await form_handler.handle(request)

        assert response.is_valid is False
        assert response.error_message == "Name is required"

    @pytest.mark.asyncio
    async def test_whitespace_name_validation(self, form_handler):
        """Test validation fails for whitespace-only name."""
        request = FormValidationRequest(inputs={"name": "   "})

        response = await form_handler.handle(request)

        assert response.is_valid is False
        assert response.error_message == "Name is required"

    @pytest.mark.asyncio
    async def test_short_name_validation(self, form_handler):
        """Test validation fails for name too short."""
        request = FormValidationRequest(inputs={"name": "ab"})

        response = await form_handler.handle(request)

        assert response.is_valid is False
        assert response.error_message == "Name must be at least 3 characters"

    @pytest.mark.asyncio
    async def test_missing_name_field(self, form_handler):
        """Test validation fails when required field is missing."""
        request = FormValidationRequest(inputs={})

        response = await form_handler.handle(request)

        assert response.is_valid is False
        assert response.error_message == "Name is required"

    @pytest.mark.asyncio
    async def test_handle_unsupported_request_type(self, form_handler):
        """Test that unsupported request types raise ValueError."""
        invalid_request = {"type": "invalid"}

        with pytest.raises(ValueError, match="Unsupported request type"):
            await form_handler.handle(invalid_request)


class TestFormHandlerErrorDisplay:
    """Test error display methods."""

    def test_show_error(self, form_handler, mock_error_widget):
        """Test showing error message in widget."""
        error_message = "This field is required"

        form_handler.show_error(mock_error_widget, error_message)

        mock_error_widget.update.assert_called_once()
        call_args = mock_error_widget.update.call_args[0][0]
        assert "This field is required" in call_args
        assert "[red]" in call_args  # Check for error formatting

    def test_show_error_formatting(self, form_handler, mock_error_widget):
        """Test that error message uses red color formatting."""
        form_handler.show_error(mock_error_widget, "Error!")

        call_args = mock_error_widget.update.call_args[0][0]
        assert call_args == "[red]Error![/red]"

    def test_clear_error(self, form_handler, mock_error_widget):
        """Test clearing error message."""
        form_handler.clear_error(mock_error_widget)

        mock_error_widget.update.assert_called_once_with("")

    def test_show_then_clear_error(self, form_handler, mock_error_widget):
        """Test showing then clearing error in sequence."""
        form_handler.show_error(mock_error_widget, "Error!")
        assert mock_error_widget.update.call_count == 1

        form_handler.clear_error(mock_error_widget)
        assert mock_error_widget.update.call_count == 2


class TestFormHandlerValidateAndShowError:
    """Test validate_and_show_error convenience method."""

    def test_valid_inputs_calls_callback(self, form_handler, mock_error_widget):
        """Test that callback is called when validation passes."""
        callback = Mock()
        inputs = {"name": "Valid Name"}

        result = form_handler.validate_and_show_error(
            mock_error_widget,
            inputs,
            callback,
        )

        assert result is True
        callback.assert_called_once()
        mock_error_widget.update.assert_called_once_with("")

    def test_invalid_inputs_shows_error(self, form_handler, mock_error_widget):
        """Test that error is shown when validation fails."""
        callback = Mock()
        inputs = {"name": ""}

        result = form_handler.validate_and_show_error(
            mock_error_widget,
            inputs,
            callback,
        )

        assert result is False
        callback.assert_not_called()
        assert mock_error_widget.update.called

    def test_invalid_inputs_error_message(self, form_handler, mock_error_widget):
        """Test that specific error message is shown."""
        callback = Mock()
        inputs = {"name": "ab"}  # Too short

        form_handler.validate_and_show_error(
            mock_error_widget,
            inputs,
            callback,
        )

        call_args = mock_error_widget.update.call_args[0][0]
        assert "at least 3 characters" in call_args

    def test_validate_and_show_error_returns_bool(
        self, form_handler, mock_error_widget
    ):
        """Test that return value is boolean."""
        # Valid case
        result_valid = form_handler.validate_and_show_error(
            mock_error_widget,
            {"name": "Valid"},
            Mock(),
        )
        assert isinstance(result_valid, bool)
        assert result_valid is True

        # Invalid case
        result_invalid = form_handler.validate_and_show_error(
            mock_error_widget,
            {"name": ""},
            Mock(),
        )
        assert isinstance(result_invalid, bool)
        assert result_invalid is False


class TestFormHandlerMultipleErrors:
    """Test handling multiple different input validations."""

    class EmailFormHandler(FormHandler):
        """FormHandler with email validation."""

        def validate_inputs(self, inputs: dict) -> tuple[bool, str]:
            if "email" not in inputs:
                return False, "Email is required"
            if "@" not in inputs["email"]:
                return False, "Invalid email format"
            return True, ""

    @pytest.mark.asyncio
    async def test_email_validation_failure(self, error_display_service):
        """Test email validation."""
        handler = self.EmailFormHandler(error_display_service=error_display_service)
        request = FormValidationRequest(inputs={"email": "invalid"})

        response = await handler.handle(request)

        assert response.is_valid is False
        assert response.error_message == "Invalid email format"

    @pytest.mark.asyncio
    async def test_email_validation_success(self, error_display_service):
        """Test email validation success."""
        handler = self.EmailFormHandler(error_display_service=error_display_service)
        request = FormValidationRequest(inputs={"email": "user@example.com"})

        response = await handler.handle(request)

        assert response.is_valid is True


class TestFormHandlerAbstractMethods:
    """Test that abstract methods must be implemented."""

    def test_cannot_instantiate_abstract_class(self, error_display_service):
        """Test that FormHandler cannot be instantiated directly."""
        with pytest.raises(TypeError, match="abstract"):
            FormHandler(error_display_service=error_display_service)


class TestFormHandlerEdgeCases:
    """Test edge cases and boundary conditions."""

    @pytest.mark.asyncio
    async def test_handle_empty_inputs_dict(self, form_handler):
        """Test handling empty inputs dictionary."""
        request = FormValidationRequest(inputs={})

        response = await form_handler.handle(request)

        assert response.is_valid is False

    def test_show_error_multiple_times(self, form_handler, mock_error_widget):
        """Test that showing different errors works correctly."""
        form_handler.show_error(mock_error_widget, "First error")
        form_handler.show_error(mock_error_widget, "Second error")

        assert mock_error_widget.update.call_count == 2
        calls = [call[0][0] for call in mock_error_widget.update.call_args_list]
        assert "First error" in calls[0]
        assert "Second error" in calls[1]
