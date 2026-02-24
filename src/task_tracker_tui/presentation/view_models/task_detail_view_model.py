"""Task Detail View Model - contains all data needed to render task detail screen."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class TaskDetailViewModel:
    """ViewModel for task detail screen.
    
    Contains all formatted data needed to display task details.
    Application layer returns this, screens just render strings.
    """

    task_id: str
    stage_uuid: str
    created_at: datetime
    is_completed: bool
    is_running: bool
    status_display: str  # Formatted status string with colors
    elapsed_time_display: str  # Formatted elapsed time
    completed_at_display: str | None = None
    notes: str = ""
    errors: dict[str, str] = field(default_factory=dict)  # Error messages to display
