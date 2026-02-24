"""Message for requesting navigation to another screen."""

from textual.message import Message


class NavigateTo(Message):
    """Message posted by screens to request navigation to another screen.
    
    Attributes:
        screen_name: Name of the target screen to navigate to
        kwargs: Optional arguments to pass to the target screen (e.g., task_id)
    """
    
    def __init__(self, screen_name: str, **kwargs) -> None:
        """Initialize navigation message.
        
        Args:
            screen_name: Name of the target screen
            **kwargs: Arguments to pass to the target screen
        """
        super().__init__()
        self.screen_name = screen_name
        self.kwargs = kwargs
