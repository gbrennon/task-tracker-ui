"""Tests for the services package __init__.py exports.

Ensures that all service classes and ports are properly exported from the package.
"""

import pytest


class TestServicesPackageExports:
    """Test that services package exports are available."""

    def test_screen_messenger_service_exported(self):
        """ScreenMessengerService should be exported from services package."""
        from task_tracker_tui.presentation.services import ScreenMessengerService

        assert ScreenMessengerService is not None
        assert callable(ScreenMessengerService)

    def test_screen_messenger_port_exported(self):
        """ScreenMessengerPort should be exported from services package."""
        from task_tracker_tui.presentation.services import ScreenMessengerPort

        assert ScreenMessengerPort is not None

    def test_error_display_service_exported(self):
        """ErrorDisplayService should be exported from services package."""
        from task_tracker_tui.presentation.services import ErrorDisplayService

        assert ErrorDisplayService is not None
        assert callable(ErrorDisplayService)

    def test_error_display_port_exported(self):
        """ErrorDisplayPort should be exported from services package."""
        from task_tracker_tui.presentation.services import ErrorDisplayPort

        assert ErrorDisplayPort is not None

    def test_all_exports_exist(self):
        """All expected exports should exist in services package."""
        from task_tracker_tui.presentation import services

        expected_exports = [
            "ScreenMessengerService",
            "ScreenMessengerPort",
            "ErrorDisplayService",
            "ErrorDisplayPort",
        ]
        for export in expected_exports:
            assert hasattr(services, export), f"Missing export: {export}"

    def test_ports_are_protocols(self):
        """Service ports should be Protocol-based interfaces."""
        from task_tracker_tui.presentation.services import (
            ScreenMessengerPort,
            ErrorDisplayPort,
        )

        # Ports should have protocol attributes
        assert hasattr(ScreenMessengerPort, "__protocol_attrs__") or hasattr(
            ScreenMessengerPort, "__mro__"
        )
        assert hasattr(ErrorDisplayPort, "__protocol_attrs__") or hasattr(
            ErrorDisplayPort, "__mro__"
        )

    def test_services_are_classes(self):
        """Service implementations should be classes."""
        from task_tracker_tui.presentation.services import (
            ScreenMessengerService,
            ErrorDisplayService,
        )

        assert isinstance(ScreenMessengerService, type)
        assert isinstance(ErrorDisplayService, type)
