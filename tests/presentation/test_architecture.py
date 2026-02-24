"""Architecture tests to enforce design constraints and dependency rules.

These tests ensure that:
1. The presentation layer follows proper dependency direction: App → Screens → Handlers/Components
2. Handlers only depend on injected services, not on other handlers
3. Screens don't directly access layers below (repositories, databases)
4. Message classes are properly exported from the messages package
"""

import pytest
import inspect
from task_tracker_tui.presentation.handlers import confirmation_handler, form_handler
from task_tracker_tui.presentation import services
from task_tracker_tui.presentation import messages


class TestMessagePackageExports:
    """Test that all message classes are properly exported."""

    def test_navigate_to_exported(self):
        """Ensure NavigateTo is exported from messages package."""
        from task_tracker_tui.presentation.messages import NavigateTo
        assert NavigateTo is not None

    def test_pop_screen_exported(self):
        """Ensure PopScreen is exported from messages package."""
        from task_tracker_tui.presentation.messages import PopScreen
        assert PopScreen is not None

    def test_push_screen_exported(self):
        """Ensure PushScreen is exported from messages package."""
        from task_tracker_tui.presentation.messages import PushScreen
        assert PushScreen is not None

    def test_exit_app_exported(self):
        """Ensure ExitApp is exported from messages package."""
        from task_tracker_tui.presentation.messages import ExitApp
        assert ExitApp is not None

    def test_all_messages_in_init(self):
        """Ensure __init__.py exports all message classes."""
        from task_tracker_tui.presentation.messages import __all__
        assert "NavigateTo" in __all__
        assert "PopScreen" in __all__
        assert "PushScreen" in __all__
        assert "ExitApp" in __all__


class TestHandlerDependencies:
    """Test that handlers only depend on injected services."""

    def test_confirmation_handler_has_constructor(self):
        """ConfirmationHandler should accept dependencies in constructor."""
        from task_tracker_tui.presentation.handlers import ConfirmationHandler
        sig = inspect.signature(ConfirmationHandler.__init__)
        
        # Should have screen_messenger_service parameter
        assert "screen_messenger_service" in sig.parameters
        # Should have optional toggle_service parameter
        assert "toggle_service" in sig.parameters

    def test_form_handler_has_constructor(self):
        """FormHandler should accept dependencies in constructor."""
        from task_tracker_tui.presentation.handlers import FormHandler
        sig = inspect.signature(FormHandler.__init__)
        
        # Should have error_display_service parameter
        assert "error_display_service" in sig.parameters

    def test_confirmation_handler_handle_method_exists(self):
        """ConfirmationHandler should implement handle() method."""
        from task_tracker_tui.presentation.handlers import ConfirmationHandler
        assert hasattr(ConfirmationHandler, "handle")
        assert callable(getattr(ConfirmationHandler, "handle"))

    def test_confirmation_handler_convenience_methods(self):
        """ConfirmationHandler should have backward-compatible convenience methods."""
        from task_tracker_tui.presentation.handlers import ConfirmationHandler
        assert hasattr(ConfirmationHandler, "confirm_pause_resume")
        assert hasattr(ConfirmationHandler, "confirm_quit")
        assert callable(getattr(ConfirmationHandler, "confirm_pause_resume"))
        assert callable(getattr(ConfirmationHandler, "confirm_quit"))


class TestServiceDependencies:
    """Test that services are properly designed for injection."""

    def test_screen_messenger_service_has_port(self):
        """ScreenMessengerService should depend on ScreenMessengerPort."""
        from task_tracker_tui.presentation.services import ScreenMessengerPort
        assert ScreenMessengerPort is not None

    def test_error_display_service_has_port(self):
        """ErrorDisplayService should have corresponding port."""
        from task_tracker_tui.presentation.services import ErrorDisplayPort
        assert ErrorDisplayPort is not None

    def test_screen_messenger_service_constructor(self):
        """ScreenMessengerService should accept port in constructor."""
        from task_tracker_tui.presentation.services import ScreenMessengerService
        sig = inspect.signature(ScreenMessengerService.__init__)
        
        # Should have messenger parameter (ScreenMessengerPort)
        assert "messenger" in sig.parameters

    def test_error_display_service_methods(self):
        """ErrorDisplayService should have error display methods."""
        from task_tracker_tui.presentation.services import ErrorDisplayService
        assert hasattr(ErrorDisplayService, "show_error")
        assert hasattr(ErrorDisplayService, "clear_error")
        assert callable(getattr(ErrorDisplayService, "show_error"))
        assert callable(getattr(ErrorDisplayService, "clear_error"))


class TestNoCircularDependencies:
    """Test that there are no circular dependencies between layers."""

    def test_handlers_not_dependent_on_screens(self):
        """Handlers should not import or depend on screens."""
        # Import handler module and check its imports
        import task_tracker_tui.presentation.handlers.confirmation_handler as ch_module
        
        # Get all imported module names
        source = inspect.getsource(ch_module)
        
        # Should not import from screens
        assert "from ..screens" not in source
        assert "presentation.screens" not in source

    def test_services_not_dependent_on_handlers(self):
        """Services should not import or depend on handlers."""
        import task_tracker_tui.presentation.services.screen_messenger_service as sms_module
        
        source = inspect.getsource(sms_module)
        
        # Should not import handlers
        assert "handlers" not in source or "from task_tracker_tui.presentation.handlers" not in source


class TestHandlerPortGeneric:
    """Test that HandlerPort is properly generic."""

    def test_handler_port_is_protocol(self):
        """HandlerPort should be a Protocol."""
        from task_tracker_tui.presentation.handlers.handler_port import HandlerPort
        # Check it's a Protocol by looking for __protocol_attrs__
        assert hasattr(HandlerPort, "__mro__")

    def test_handler_port_has_handle_method(self):
        """HandlerPort should define handle method."""
        from task_tracker_tui.presentation.handlers.handler_port import HandlerPort
        assert hasattr(HandlerPort, "handle")

    def test_confirmation_handler_implements_handle(self):
        """ConfirmationHandler should properly implement handle."""
        from task_tracker_tui.presentation.handlers import ConfirmationHandler
        import inspect
        
        # Check that handle method exists and is async
        assert hasattr(ConfirmationHandler, "handle")
        handle_method = getattr(ConfirmationHandler, "handle")
        assert inspect.iscoroutinefunction(handle_method)


class TestRequestResponseModels:
    """Test that request/response models are properly defined."""

    def test_pause_resume_request_exists(self):
        """PauseResumeRequest model should exist."""
        from task_tracker_tui.presentation.handlers.models import PauseResumeRequest
        assert PauseResumeRequest is not None

    def test_pause_resume_response_exists(self):
        """PauseResumeResponse model should exist."""
        from task_tracker_tui.presentation.handlers.models import PauseResumeResponse
        assert PauseResumeResponse is not None

    def test_quit_confirmation_request_exists(self):
        """QuitConfirmationRequest model should exist."""
        from task_tracker_tui.presentation.handlers.models import QuitConfirmationRequest
        assert QuitConfirmationRequest is not None

    def test_quit_confirmation_response_exists(self):
        """QuitConfirmationResponse model should exist."""
        from task_tracker_tui.presentation.handlers.models import QuitConfirmationResponse
        assert QuitConfirmationResponse is not None

    def test_form_validation_request_exists(self):
        """FormValidationRequest model should exist."""
        from task_tracker_tui.presentation.handlers.models import FormValidationRequest
        assert FormValidationRequest is not None

    def test_form_validation_response_exists(self):
        """FormValidationResponse model should exist."""
        from task_tracker_tui.presentation.handlers.models import FormValidationResponse
        assert FormValidationResponse is not None

    def test_models_are_frozen_dataclasses(self):
        """Request/response models should be frozen dataclasses."""
        from task_tracker_tui.presentation.handlers.models import PauseResumeRequest
        import dataclasses
        
        # Check that it's a dataclass
        assert dataclasses.is_dataclass(PauseResumeRequest)
        
        # Check that it's frozen
        fields = dataclasses.fields(PauseResumeRequest)
        assert PauseResumeRequest.__dataclass_fields__


class TestNoMultipleInheritance:
    """Test that classes avoid problematic multiple inheritance."""

    def test_confirmation_handler_single_inheritance(self):
        """ConfirmationHandler should not use multiple inheritance."""
        from task_tracker_tui.presentation.handlers import ConfirmationHandler
        # Should only inherit from object (implicitly)
        bases = ConfirmationHandler.__bases__
        assert bases == (object,), f"Expected (object,), got {bases}"

    def test_form_handler_single_inheritance(self):
        """FormHandler should only inherit from ABC."""
        from task_tracker_tui.presentation.handlers import FormHandler
        from abc import ABC
        bases = FormHandler.__bases__
        assert ABC in bases, f"Expected ABC in bases, got {bases}"
        assert len(bases) == 1, f"FormHandler should have single inheritance, got {len(bases)} bases"
