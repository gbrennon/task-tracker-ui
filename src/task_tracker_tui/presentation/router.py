"""Navigation/Routing system for screen management."""

from enum import StrEnum


class ScreenName(StrEnum):
    """Enumeration of all available screens."""
    HOME = "home"
    CREATE_TASK = "create_task"
    TASK_LIST = "task_list"
    TASK_DETAIL = "task_detail"
    ACTIVE_TASK = "active_task"
    COMPLETE_TASK = "complete_task"
    TASK_SUMMARY = "task_summary"


class Router:
    """Central navigation router for the application."""

    def __init__(self, app):
        """Initialize router with app reference."""
        self.app = app
        self._screen_registry = {}

    def register_screen(self, name: ScreenName, screen_class):
        """Register a screen class for a route."""
        self._screen_registry[name] = screen_class

    def navigate_to(self, screen_name: ScreenName, **kwargs):
        """Navigate to a screen by name.

        Args:
            screen_name: The ScreenName enum value
            **kwargs: Arguments to pass to the screen constructor
        """
        if screen_name not in self._screen_registry:
            raise ValueError(f"Unknown screen: {screen_name}")

        screen_class = self._screen_registry[screen_name]
        screen = screen_class(**kwargs) if kwargs else screen_class()
        self.app.push_screen(screen)

    def push_screen(self, screen_name: ScreenName, **kwargs):
        """Alias for navigate_to - push screen onto stack."""
        self.navigate_to(screen_name, **kwargs)

    def pop_screen(self):
        """Go back to previous screen."""
        self.app.pop_screen()

    def switch_screen(self, screen_name: ScreenName, **kwargs):
        """Switch to a screen (replaces current screen)."""
        if screen_name not in self._screen_registry:
            raise ValueError(f"Unknown screen: {screen_name}")

        screen_class = self._screen_registry[screen_name]
        screen = screen_class(**kwargs) if kwargs else screen_class()

        try:
            self.app.pop_screen()
        except RuntimeError:
            # No screen to pop
            pass
        self.app.push_screen(screen)
