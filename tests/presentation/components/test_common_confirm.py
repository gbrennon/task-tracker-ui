"""Tests for CommonConfirm modal component."""

import pytest
from unittest.mock import MagicMock

from task_tracker_tui.presentation.components.common_confirm import CommonConfirm


@pytest.mark.unit
class TestCommonConfirm:
    def test_init_basic(self):
        """Test basic CommonConfirm initialization."""
        dialog = CommonConfirm(message="Are you sure?")
        assert dialog.message == "Are you sure?"
        assert dialog.on_confirm is None
        assert dialog.on_cancel is None
        assert dialog.yes_label == "Yes"
        assert dialog.no_label == "No"
    
    def test_init_with_callbacks(self):
        """Test CommonConfirm initialization with callbacks."""
        on_confirm = MagicMock()
        on_cancel = MagicMock()
        
        dialog = CommonConfirm(
            message="Delete?",
            on_confirm=on_confirm,
            on_cancel=on_cancel
        )
        
        assert dialog.message == "Delete?"
        assert dialog.on_confirm == on_confirm
        assert dialog.on_cancel == on_cancel
    
    def test_init_with_custom_labels(self):
        """Test CommonConfirm with custom button labels."""
        dialog = CommonConfirm(
            message="Test",
            yes_label="Confirm",
            no_label="Reject"
        )
        
        assert dialog.yes_label == "Confirm"
        assert dialog.no_label == "Reject"
    
    def test_init_with_dismiss_fn(self):
        """Test CommonConfirm with custom dismiss function."""
        dismiss_fn = MagicMock()
        dialog = CommonConfirm(
            message="Test",
            dismiss_fn=dismiss_fn
        )
        
        assert dialog._dismiss_fn == dismiss_fn
    
    def test_default_dismiss_fn(self):
        """Test that default dismiss_fn is set."""
        dialog = CommonConfirm(message="Test")
        assert dialog._dismiss_fn == dialog.dismiss
    
    def test_compose_creates_elements(self):
        """Test that compose creates dialog elements."""
        dialog = CommonConfirm(message="Test message")
        widgets = list(dialog.compose())
        assert len(widgets) > 0
    
    def test_multiple_instances(self):
        """Test creating multiple dialog instances."""
        dialog1 = CommonConfirm(message="First")
        dialog2 = CommonConfirm(message="Second")
        
        assert dialog1.message == "First"
        assert dialog2.message == "Second"
    
    def test_all_parameters_together(self):
        """Test initialization with all parameters."""
        on_confirm = MagicMock()
        on_cancel = MagicMock()
        dismiss_fn = MagicMock()
        
        dialog = CommonConfirm(
            message="Complete task?",
            on_confirm=on_confirm,
            on_cancel=on_cancel,
            yes_label="Complete",
            no_label="Cancel",
            dismiss_fn=dismiss_fn
        )
        
        assert dialog.message == "Complete task?"
        assert dialog.on_confirm == on_confirm
        assert dialog.on_cancel == on_cancel
        assert dialog.yes_label == "Complete"
        assert dialog.no_label == "Cancel"
        assert dialog._dismiss_fn == dismiss_fn


@pytest.mark.unit
class TestCommonConfirmHandlers:
    """Test async event handlers for yes/no buttons."""

    @pytest.mark.asyncio
    async def test_handle_yes_calls_sync_on_confirm(self):
        on_confirm = MagicMock(return_value=None)
        dismiss_fn = MagicMock()
        dialog = CommonConfirm(message="Test", on_confirm=on_confirm, dismiss_fn=dismiss_fn)

        await dialog.handle_yes()

        on_confirm.assert_called_once()
        dismiss_fn.assert_called_once_with(True)

    @pytest.mark.asyncio
    async def test_handle_yes_awaits_async_on_confirm(self):
        async def async_confirm():
            pass

        dismiss_fn = MagicMock()
        dialog = CommonConfirm(message="Test", on_confirm=async_confirm, dismiss_fn=dismiss_fn)

        await dialog.handle_yes()

        dismiss_fn.assert_called_once_with(True)

    @pytest.mark.asyncio
    async def test_handle_yes_with_no_callback_still_dismisses(self):
        dismiss_fn = MagicMock()
        dialog = CommonConfirm(message="Test", dismiss_fn=dismiss_fn)

        await dialog.handle_yes()

        dismiss_fn.assert_called_once_with(True)

    @pytest.mark.asyncio
    async def test_handle_no_calls_sync_on_cancel(self):
        on_cancel = MagicMock(return_value=None)
        dismiss_fn = MagicMock()
        dialog = CommonConfirm(message="Test", on_cancel=on_cancel, dismiss_fn=dismiss_fn)

        await dialog.handle_no()

        on_cancel.assert_called_once()
        dismiss_fn.assert_called_once_with(False)

    @pytest.mark.asyncio
    async def test_handle_no_awaits_async_on_cancel(self):
        async def async_cancel():
            pass

        dismiss_fn = MagicMock()
        dialog = CommonConfirm(message="Test", on_cancel=async_cancel, dismiss_fn=dismiss_fn)

        await dialog.handle_no()

        dismiss_fn.assert_called_once_with(False)

    @pytest.mark.asyncio
    async def test_handle_no_with_no_callback_still_dismisses(self):
        dismiss_fn = MagicMock()
        dialog = CommonConfirm(message="Test", dismiss_fn=dismiss_fn)

        await dialog.handle_no()

        dismiss_fn.assert_called_once_with(False)


@pytest.mark.unit
class TestCommonConfirmCompose:
    """Test CommonConfirm compose functionality."""
    
    def test_compose_creates_container(self):
        """Test that compose creates a container."""
        dialog = CommonConfirm(message="Test")
        widgets = list(dialog.compose())
        assert len(widgets) > 0
    
    def test_compose_with_callbacks_and_labels(self):
        """Test compose with all parameters."""
        dialog = CommonConfirm(
            message="Custom message",
            on_confirm=MagicMock(),
            on_cancel=MagicMock(),
            yes_label="Accept",
            no_label="Reject"
        )
        widgets = list(dialog.compose())
        assert len(widgets) > 0
        assert dialog.yes_label == "Accept"
        assert dialog.no_label == "Reject"
