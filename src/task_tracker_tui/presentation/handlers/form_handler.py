"""Base handler for form-based screens."""

from abc import ABC, abstractmethod
from typing import Callable

from textual.widgets import Static

from ..services import ErrorDisplayService
from .handler_port import HandlerPort
from .models import FormValidationRequest, FormValidationResponse


class FormHandler(ABC):
    """Handler for form validation in screens.
    
    This class encapsulates form validation logic for screens like
    CreateTaskScreen and CompleteTaskScreen, reducing duplication.
    
    Implements the HandlerPort protocol by accepting FormValidationRequest
    and returning FormValidationResponse.
    
    All dependencies are injected to ensure testability:
    - error_display_service: For showing/clearing validation errors
    """

    def __init__(self, error_display_service: ErrorDisplayService):
        """Initialize handler with injected dependencies.
        
        Args:
            error_display_service: Service for displaying errors in widgets
        """
        self.error_display_service = error_display_service

    async def handle(self, request: FormValidationRequest) -> FormValidationResponse:
        """Handle form validation request.
        
        Args:
            request: FormValidationRequest with inputs to validate
            
        Returns:
            FormValidationResponse with validation results
            
        Raises:
            ValueError: If request type is not supported
        """
        if isinstance(request, FormValidationRequest):
            return await self._validate(request)
        else:
            raise ValueError(f"Unsupported request type: {type(request).__name__}")

    async def _validate(self, request: FormValidationRequest) -> FormValidationResponse:
        """Validate form inputs.
        
        Args:
            request: FormValidationRequest with inputs
            
        Returns:
            FormValidationResponse with validation result
        """
        is_valid, error_message = self.validate_inputs(request.inputs)
        return FormValidationResponse(is_valid=is_valid, error_message=error_message)

    @abstractmethod
    def validate_inputs(self, inputs: dict) -> tuple[bool, str]:
        """Validate the form inputs.
        
        Must be implemented by subclasses.
        
        Args:
            inputs: Dictionary of input values to validate
        
        Returns:
            Tuple of (is_valid, error_message)
            If is_valid is True, error_message is ignored.
        """
        pass

    def show_error(self, error_widget: Static, message: str) -> None:
        """Display an error message in the given widget.
        
        Args:
            error_widget: The Static widget to display the error in
            message: The error message to display
        """
        self.error_display_service.show_error(error_widget, message)

    def clear_error(self, error_widget: Static) -> None:
        """Clear any error message from the widget.
        
        Args:
            error_widget: The Static widget to clear
        """
        self.error_display_service.clear_error(error_widget)

    def validate_and_show_error(
        self,
        error_widget: Static,
        inputs: dict,
        on_valid: Callable[[], None],
    ) -> bool:
        """Validate inputs and display error if invalid.
        
        Convenience method that combines validation with error display.
        Calls on_valid callback only if validation passes.
        
        Args:
            error_widget: Widget to show error in
            inputs: Dictionary of inputs to validate
            on_valid: Callback to invoke if validation passes
            
        Returns:
            True if validation passed, False otherwise
        """
        is_valid, error_message = self.validate_inputs(inputs)
        
        if is_valid:
            self.clear_error(error_widget)
            on_valid()
            return True
        else:
            self.show_error(error_widget, error_message)
            return False
