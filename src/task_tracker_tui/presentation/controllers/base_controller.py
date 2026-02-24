"""Base controller for UI workflow orchestration."""

from typing import Protocol

from task_tracker_tui.core.ports import NavigatorPort


class BaseController(Protocol):
    """Base protocol for all controllers.
    
    Controllers are presentation-specific (not a layer boundary).
    They orchestrate UI workflows by:
    - Handling user interactions
    - Calling application use cases
    - Managing dialogs/confirmations
    - Controlling navigation
    
    Controllers own UI workflows but delegate business logic to
    application use cases.
    """

    def __init__(self, navigator: NavigatorPort):
        """Initialize controller with navigator dependency.
        
        Args:
            navigator: Port for controlling navigation
        """
        ...
