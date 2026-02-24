"""Tests for the handlers package __init__.py exports.

Ensures that all handler classes are properly exported from the package.
"""

import pytest


class TestHandlersPackageExports:
    """Test that handlers package exports are available."""

    def test_confirmation_handler_exported(self):
        """ConfirmationHandler should be exported from handlers package."""
        from task_tracker_tui.presentation.handlers import ConfirmationHandler

        assert ConfirmationHandler is not None
        assert callable(ConfirmationHandler)

    def test_form_handler_exported(self):
        """FormHandler should be exported from handlers package."""
        from task_tracker_tui.presentation.handlers import FormHandler

        assert FormHandler is not None
        assert callable(FormHandler)

    def test_handler_port_can_be_imported(self):
        """HandlerPort should be importable from handlers.handler_port module."""
        from task_tracker_tui.presentation.handlers.handler_port import HandlerPort

        assert HandlerPort is not None

    def test_all_exports_in_init(self):
        """All expected exports should exist in handlers package __all__."""
        from task_tracker_tui.presentation import handlers

        expected_in_all = ["ConfirmationHandler", "FormHandler"]
        for export in expected_in_all:
            assert hasattr(handlers, export), f"Missing export: {export}"

    def test_models_accessible_via_models_module(self):
        """Models are in separate module, not in handlers __init__."""
        # This is fine - models are accessed via models.py directly
        from task_tracker_tui.presentation.handlers.models import PauseResumeRequest

        assert PauseResumeRequest is not None

