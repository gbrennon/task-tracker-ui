from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from task_tracker_tui.core.models.task_timer import TaskTimer


@dataclass
class Task:
    """Domain entity representing a transcript review task."""

    title: str
    description: str
    timer: TaskTimer = field(default_factory=TaskTimer)
    task_id: str | None = None
    stage_uuid: str | None = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: datetime | None = None
    notes: str = ""

    def start_timer(self) -> None:
        """Start the task timer."""
        self.timer.start()

    def pause_timer(self) -> None:
        """Pause the task timer."""
        self.timer.pause()

    def complete(self) -> None:
        """Mark task as complete and stop timer."""
        self.timer.pause()
        self.completed_at = datetime.now()

    def is_completed(self) -> bool:
        """Check if task is completed."""
        return self.completed_at is not None

    def to_dict(self) -> dict:
        """Serialize to dictionary for persistence."""
        return {
            "task_id": self.task_id,
            "stage_uuid": self.stage_uuid,
            "title": self.title,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "elapsed_minutes": self.timer.elapsed_minutes,
            "is_running": self.timer.is_running,
            "started_at": self.timer.started_at.isoformat() if self.timer.started_at else None,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Deserialize from dictionary."""
        is_running = data.get("is_running", False)
        started_at = None

        if is_running and data.get("started_at"):
            started_at = datetime.fromisoformat(data["started_at"])

        timer = TaskTimer(
            elapsed_minutes=data.get("elapsed_minutes", 0.0),
            is_running=is_running,
            started_at=started_at,
        )

        return cls(
            task_id=data["task_id"],
            stage_uuid=data["stage_uuid"],
            title=data.get("title", ""),
            description=data.get("description", ""),
            created_at=datetime.fromisoformat(data.get("created_at")),
            completed_at=datetime.fromisoformat(data["completed_at"]) if data.get("completed_at") else None,
            timer=timer,
            notes=data.get("notes", ""),
        )
