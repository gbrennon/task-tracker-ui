"""Service for posting screen navigation and control messages."""

from typing import Any, Protocol

from textual.screen import Screen

from ..messages import NavigateTo, PopScreen, PushScreen, ExitApp


class ScreenMessengerPort(Protocol):
    """Port for services that post screen control messages."""

    def post_message(self, message: Any) -> bool:
        """Post a message to the screen's message handler.
        
        Args:
            message: The message to post
            
        Returns:
            True if message was posted successfully
        """
        ...


class ScreenMessengerService:
    """Service for posting screen navigation and control messages.
    
    This service provides convenient methods for screens to request
    navigation, modal dialogs, and application exit without directly
    knowing about the messaging system.
    
    All methods wrap message posting to reduce boilerplate in screens.
    """

    def __init__(self, messenger: ScreenMessengerPort):
        """Initialize service with message poster.
        
        Args:
            messenger: Object that can post messages (typically a Screen instance)
        """
        self.messenger = messenger

    def navigate_to(self, screen_name: str, **kwargs) -> None:
        """Request navigation to another screen.
        
        Args:
            screen_name: Name of the target screen
            **kwargs: Arguments to pass to the target screen (e.g., task_id)
        """
        self.messenger.post_message(NavigateTo(screen_name, **kwargs))

    def push_modal(self, screen: Screen) -> None:
        """Request to push a modal screen onto the stack.
        
        Args:
            screen: The modal screen to push (e.g., CommonConfirm, ConfirmDialog)
        """
        self.messenger.post_message(PushScreen(screen))

    def pop_current_screen(self) -> None:
        """Request to pop the current screen from the stack."""
        self.messenger.post_message(PopScreen())

    def exit_application(self) -> None:
        """Request to exit the entire application."""
        self.messenger.post_message(ExitApp())
