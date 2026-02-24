"""Base screen for all application screens."""

from textual.screen import Screen

from task_tracker_tui.core.ports import NavigatorPort


class AppScreen(Screen):
    """Base screen for all application screens.
    
    All screens must inject a NavigatorPort (owned by application layer).
    This keeps screens focused on rendering/handling input, delegating
    navigation and business logic elsewhere.
    """

    def __init__(self, navigator: NavigatorPort, **kwargs):
        """Initialize screen with navigator port.
        
        Args:
            navigator: Implementation of NavigatorPort for controlling navigation
            **kwargs: Additional arguments for Screen
        """
        super().__init__(**kwargs)
        self.navigator = navigator
