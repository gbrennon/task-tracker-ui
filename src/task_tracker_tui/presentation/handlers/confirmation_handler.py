"""Handler for confirmation dialogs (pause/resume, quit, etc)."""

from typing import Callable, Awaitable

from task_tracker_tui.core.ports.toggle_task_timer_port import (
    ToggleTaskTimerPort,
    ToggleTaskTimerRequest,
)
from ..components.common_confirm import CommonConfirm
from ..services import ScreenMessengerService
from .models import (
    PauseResumeRequest,
    PauseResumeResponse,
    QuitConfirmationRequest,
    QuitConfirmationResponse,
    GenericConfirmationRequest,
    GenericConfirmationResponse,
)


class ConfirmationHandler:
    """Encapsulates confirmation dialog logic for screens.
    
    This handler centralizes the pattern for showing confirmation modals
    and handling their responses, reducing duplication across screens
    (especially for pause/resume operations).
    
    All dependencies are injected for testability.
    """

    def __init__(self, screen_messenger_service: ScreenMessengerService, toggle_service: ToggleTaskTimerPort | None = None):
        """Initialize handler with required dependencies.
        
        Args:
            screen_messenger_service: Service for posting screen messages
            toggle_service: Optional toggle timer service (injected for specific operations)
        """
        self.screen_messenger_service = screen_messenger_service
        self.toggle_service = toggle_service

    async def handle(self, request) -> object:
        """Handle different confirmation request types.
        
        Args:
            request: The confirmation request (PauseResumeRequest, QuitConfirmationRequest, etc.)
            
        Returns:
            The response object matching the request type
            
        Raises:
            ValueError: If request type is not supported
            TypeError: If required dependencies are missing for the request
        """
        if isinstance(request, PauseResumeRequest):
            return await self._handle_pause_resume(request)
        elif isinstance(request, QuitConfirmationRequest):
            return await self._handle_quit(request)
        elif isinstance(request, GenericConfirmationRequest):
            return await self._handle_generic(request)
        else:
            raise ValueError(f"Unsupported request type: {type(request).__name__}")

    async def confirm_pause_resume(
        self,
        toggle_service: ToggleTaskTimerPort,
        task_id: str,
        is_running: bool,
        on_success: Callable[[], Awaitable[None]] | None = None,
    ) -> PauseResumeResponse:
        """Convenience method for screens to request pause/resume confirmation.
        
        This method wraps the request/response pattern for backward compatibility
        with existing screen code.
        
        Args:
            toggle_service: Service to toggle the task timer
            task_id: The task ID to toggle
            is_running: Whether the task is currently running
            on_success: Optional callback to invoke after confirmation
            
        Returns:
            PauseResumeResponse indicating success
        """
        request = PauseResumeRequest(
            task_id=task_id,
            is_running=is_running,
            on_success=on_success,
        )
        # Temporarily override toggle_service for this request
        original_service = self.toggle_service
        self.toggle_service = toggle_service
        try:
            return await self.handle(request)
        finally:
            self.toggle_service = original_service

    async def confirm_quit(
        self,
        on_confirm: Callable[[], Awaitable[None]] | None = None,
    ) -> QuitConfirmationResponse:
        """Convenience method for screens to request quit confirmation.
        
        This method wraps the request/response pattern for backward compatibility
        with existing screen code.
        
        Args:
            on_confirm: Optional callback to invoke after confirmation
            
        Returns:
            QuitConfirmationResponse indicating success
        """
        request = QuitConfirmationRequest(on_confirm=on_confirm)
        return await self.handle(request)

    async def _handle_pause_resume(self, request: PauseResumeRequest) -> PauseResumeResponse:
        """Handle pause/resume confirmation.
        
        Args:
            request: PauseResumeRequest with task_id, is_running, and optional callback
            
        Returns:
            PauseResumeResponse indicating success
            
        Raises:
            TypeError: If toggle_service is not initialized
        """
        if self.toggle_service is None:
            raise TypeError("toggle_service must be injected for pause/resume operations")

        action = "Pause" if request.is_running else "Resume"
        message_text = f"{action} this task?"

        async def on_confirm():
            await self.toggle_service.execute(
                ToggleTaskTimerRequest(task_id=request.task_id)
            )
            if request.on_success:
                await request.on_success()

        confirm = CommonConfirm(message_text, on_confirm=on_confirm)
        self.screen_messenger_service.push_modal(confirm)
        
        return PauseResumeResponse(success=True, message=f"Showing {action.lower()} confirmation")

    async def _handle_quit(self, request: QuitConfirmationRequest) -> QuitConfirmationResponse:
        """Handle quit application confirmation.
        
        Args:
            request: QuitConfirmationRequest with optional callback
            
        Returns:
            QuitConfirmationResponse indicating success
        """
        async def on_confirm():
            if request.on_confirm:
                await request.on_confirm()

        confirm = CommonConfirm("Are you sure you want to quit?", on_confirm=on_confirm)
        self.screen_messenger_service.push_modal(confirm)
        
        return QuitConfirmationResponse(success=True, message="Showing quit confirmation")

    async def _handle_generic(self, request: GenericConfirmationRequest) -> GenericConfirmationResponse:
        """Handle generic confirmation dialog.
        
        Args:
            request: GenericConfirmationRequest with custom message and callbacks
            
        Returns:
            GenericConfirmationResponse indicating success
        """
        async def on_confirm():
            if request.on_confirm:
                await request.on_confirm()

        async def on_cancel():
            if request.on_cancel:
                await request.on_cancel()

        confirm = CommonConfirm(
            request.message,
            on_confirm=on_confirm,
            on_cancel=on_cancel,
            yes_label=request.yes_label,
            no_label=request.no_label,
        )
        self.screen_messenger_service.push_modal(confirm)
        
        return GenericConfirmationResponse(success=True, message="Confirmation dialog shown")
