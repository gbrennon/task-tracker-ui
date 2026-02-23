from dataclasses import dataclass
from datetime import datetime


@dataclass
class TaskTimer:
    """Value object representing the task timer state."""

    elapsed_minutes: float = 0.0
    is_running: bool = False
    started_at: datetime | None = None
    paused_at: datetime | None = None

    def start(self) -> None:
        """Start or resume the timer."""
        if not self.is_running:
            self.started_at = datetime.now()
            self.is_running = True

    def pause(self) -> None:
        """Pause the timer and accumulate elapsed time."""
        if self.is_running and self.started_at:
            self.paused_at = datetime.now()
            delta = (self.paused_at - self.started_at).total_seconds() / 60.0
            self.elapsed_minutes += delta
            self.is_running = False
            self.started_at = None

    def get_current_elapsed(self) -> float:
        """Get current elapsed time including active session."""
        if self.is_running and self.started_at:
            delta = (datetime.now() - self.started_at).total_seconds() / 60.0
            return self.elapsed_minutes + delta
        return self.elapsed_minutes

    def format_elapsed(self) -> str:
        """Format elapsed time as required: 1234.5678"""
        return f"{self.get_current_elapsed():.4f}"
