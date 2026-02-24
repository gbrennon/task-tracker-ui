"""Mixin for screens to post messages without direct framework access."""

from textual.screen import Screen

from ..messages import NavigateTo, PopScreen, PushScreen, ExitApp


class ScreenMessenger:
    """Mixin that provides message-posting convenience methods for screens.
    
    This centralizes all inter-screen communication patterns, making screens
    less aware of the underlying messaging system and reducing coupling.
    """

    def navigate_to(self, screen_name: str, **kwargs) -> None:
        """Request navigation to another screen.
        
        Args:
            screen_name: Name of the target screen
            **kwargs: Arguments to pass to the target screen (e.g., task_id)
        """
        self.post_message(NavigateTo(screen_name, **kwargs))

    def push_modal(self, screen: Screen) -> None:
        """Request to push a modal screen onto the stack.
        
        Args:
            screen: The modal screen to push (e.g., CommonConfirm, ConfirmDialog)
        """
        self.post_message(PushScreen(screen))

    def pop_current_screen(self) -> None:
        """Request to pop the current screen from the stack."""
        self.post_message(PopScreen())

    def exit_application(self) -> None:
        """Request to exit the entire application."""
        self.post_message(ExitApp())
