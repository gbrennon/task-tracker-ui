"""Create Task View Model - contains all data needed to render create task screen."""

from dataclasses import dataclass, field


@dataclass
class CreateTaskViewModel:
    """ViewModel for create task screen.
    
    Contains form state and any errors to display.
    """

    task_id: str = ""
    stage_uuid: str = ""
    errors: dict[str, str] = field(default_factory=dict)
    success_message: str = ""
    is_loading: bool = False
