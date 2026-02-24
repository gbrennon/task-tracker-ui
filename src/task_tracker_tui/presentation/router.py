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
    EDIT_NOTES = "edit_notes"


class Router:
    """Central navigation router for the application."""

    def __init__(self, app, navigator):
        """Initialize router with app reference and navigator.
        
        Args:
            app: The Textual app instance
            navigator: The NavigatorPort implementation
        """
        self.app = app
        self.navigator = navigator
        self._screen_registry = {}
        
        # Map screen names to their required service parameters
        self._screen_services_map = {
            ScreenName.HOME: ['navigator', 'get_all_tasks_service'],
            ScreenName.CREATE_TASK: ['navigator', 'create_task_service'],
            ScreenName.TASK_LIST: ['navigator', 'get_all_tasks_service'],
            ScreenName.TASK_DETAIL: ['navigator', 'get_task_service'],
            ScreenName.ACTIVE_TASK: ['navigator', 'toggle_task_timer_service', 'get_task_service', 'update_task_notes_service'],
            ScreenName.COMPLETE_TASK: ['navigator', 'get_task_service', 'update_task_notes_service', 'complete_task_service'],
            ScreenName.TASK_SUMMARY: ['navigator'],
            ScreenName.EDIT_NOTES: ['navigator', 'get_task_service', 'update_task_notes_service'],
        }

    def register_screen(self, name: ScreenName, screen_class):
        """Register a screen class for a route."""
        self._screen_registry[name] = screen_class

    def _get_screen_services(self, screen_name: ScreenName):
        """Extract only the required services for a specific screen."""
        services = {}
        required = self._screen_services_map.get(screen_name, [])
        
        all_services = {
            'navigator': self.navigator,
            'create_task_service': self.app.create_task_service,
            'get_task_service': self.app.get_task_service,
            'get_all_tasks_service': self.app.get_all_tasks_service,
            'toggle_task_timer_service': self.app.toggle_task_timer_service,
            'complete_task_service': self.app.complete_task_service,
            'update_task_notes_service': self.app.update_task_notes_service,
        }
        
        for service_name in required:
            services[service_name] = all_services[service_name]
        
        return services

    def navigate_to(self, screen_name: ScreenName, **kwargs):
        """Navigate to a screen by name.

        Args:
            screen_name: The ScreenName enum value
            **kwargs: Arguments to pass to the screen constructor
        """
        if screen_name not in self._screen_registry:
            raise ValueError(f"Unknown screen: {screen_name}")

        screen_class = self._screen_registry[screen_name]
        services = self._get_screen_services(screen_name)
        screen = screen_class(**services, **kwargs) if kwargs else screen_class(**services)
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
        services = self._get_screen_services(screen_name)
        screen = screen_class(**services, **kwargs) if kwargs else screen_class(**services)

        try:
            self.app.pop_screen()
        except RuntimeError:
            # No screen to pop
            pass
        finally:
            self.app.push_screen(screen)
