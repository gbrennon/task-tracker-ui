"""Request and response dataclasses for presentation handlers."""

from dataclasses import dataclass
from typing import Callable, Awaitable


@dataclass(frozen=True)
class PauseResumeRequest:
    """Request to handle pause/resume confirmation."""
    task_id: str
    is_running: bool
    on_success: Callable[[], Awaitable[None]] | None = None


@dataclass(frozen=True)
class PauseResumeResponse:
    """Response from pause/resume handler."""
    success: bool
    message: str


@dataclass(frozen=True)
class QuitConfirmationRequest:
    """Request to handle quit confirmation."""
    on_confirm: Callable[[], Awaitable[None]] | None = None


@dataclass(frozen=True)
class QuitConfirmationResponse:
    """Response from quit confirmation handler."""
    success: bool
    message: str


@dataclass(frozen=True)
class GenericConfirmationRequest:
    """Request for generic confirmation dialog."""
    message: str
    on_confirm: Callable[[], Awaitable[None]] | None = None
    on_cancel: Callable[[], Awaitable[None]] | None = None
    yes_label: str = "Yes"
    no_label: str = "No"


@dataclass(frozen=True)
class GenericConfirmationResponse:
    """Response from generic confirmation handler."""
    success: bool
    message: str


@dataclass(frozen=True)
class FormValidationRequest:
    """Request to validate form inputs."""
    inputs: dict


@dataclass(frozen=True)
class FormValidationResponse:
    """Response from form validation."""
    is_valid: bool
    error_message: str = ""
