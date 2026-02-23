"""Tests for ConfirmDialog component."""

import pytest
from unittest.mock import MagicMock

from task_tracker_tui.presentation.components.confirm_dialog import ConfirmDialog


@pytest.mark.unit
class TestConfirmDialog:
    def test_confirm_dialog_init(self):
        """Test ConfirmDialog initialization."""
        dialog = ConfirmDialog(message="Delete this?")
        assert dialog.message == "Delete this?"
    
    def test_confirm_dialog_with_callback(self):
        """Test ConfirmDialog with confirmation callback."""
        on_confirm = MagicMock()
        dialog = ConfirmDialog(message="Confirm", on_confirm=on_confirm)
        
        assert dialog.message == "Confirm"
        assert dialog.on_confirm == on_confirm
    
    def test_confirm_dialog_compose(self):
        """Test ConfirmDialog compose creates widgets."""
        dialog = ConfirmDialog(message="Test")
        widgets = list(dialog.compose())
        assert len(widgets) > 0
    
    def test_confirm_dialog_without_callback(self):
        """Test ConfirmDialog without callback."""
        dialog = ConfirmDialog(message="Test")
        assert dialog.message == "Test"
    
    def test_confirm_dialog_multiple_instances(self):
        """Test creating multiple ConfirmDialog instances."""
        dialog1 = ConfirmDialog(message="First", on_confirm=MagicMock())
        dialog2 = ConfirmDialog(message="Second", on_confirm=MagicMock())
        
        assert dialog1.message == "First"
        assert dialog2.message == "Second"
