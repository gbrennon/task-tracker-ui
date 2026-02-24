"""Service for displaying form validation errors."""

from typing import Protocol

from textual.widgets import Static


class ErrorDisplayPort(Protocol):
    """Port for services that display form errors."""

    def show_error(self, error_widget: Static, message: str) -> None:
        """Display an error message in the given widget.
        
        Args:
            error_widget: The widget to display the error in
            message: The error message to display
        """
        ...

    def clear_error(self, error_widget: Static) -> None:
        """Clear any error message from the widget.
        
        Args:
            error_widget: The widget to clear
        """
        ...


class ErrorDisplayService:
    """Service for displaying form validation errors.
    
    Encapsulates error display logic so FormHandler doesn't need
    to know how to format or display errors.
    """

    def show_error(self, error_widget: Static, message: str) -> None:
        """Display an error message in red.
        
        Args:
            error_widget: The Static widget to display the error in
            message: The error message to display
        """
        error_widget.update(f"[red]{message}[/red]")

    def clear_error(self, error_widget: Static) -> None:
        """Clear any error message from the widget.
        
        Args:
            error_widget: The Static widget to clear
        """
        error_widget.update("")
