"""Implementation of NavigatorPort for presentation layer."""

from typing import Any

from task_tracker_tui.core.ports import NavigatorPort
from task_tracker_tui.presentation.screens.app_screen import AppScreen
from ..messages import NavigateTo, PushScreen, PopScreen, ExitApp


class PresentationNavigator(NavigatorPort):
    """Implementation of NavigatorPort for the presentation layer.

    This navigator posts messages to orchestrate screen transitions.
    It's the bridge between application layer (which owns NavigatorPort)
    and presentation layer (which implements it).

    All actual navigation is delegated to Textual's screen management
    via the app's message handler.
    """

    def __init__(self, screen: AppScreen) -> None:
        """Initialize navigator with screen reference for message posting.

        Args:
            screen: The screen instance (has post_message method)
        """
        self.screen = screen

    def navigate_to(self, screen_name: str, **kwargs: Any) -> None:
        """Request navigation to another screen.

        Args:
            screen_name: Name of the target screen
            **kwargs: Arguments to pass to the target screen
        """
        self.screen.post_message(NavigateTo(screen_name, **kwargs))

    def push_modal(self, screen: Any) -> None:
        """Request to push a modal screen onto the stack.

        Args:
            screen: The modal screen to push
        """
        self.screen.post_message(PushScreen(screen))

    def pop_current_screen(self) -> None:
        """Request to pop the current screen from the stack."""
        self.screen.post_message(PopScreen())

    def exit_application(self) -> None:
        """Request to exit the entire application."""
        self.screen.post_message(ExitApp())
