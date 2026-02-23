from unittest.mock import create_autospec

from task_tracker_tui.core.ports.task_repository import TaskRepository
from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest
from task_tracker_tui.core.services.toggle_task_timer_service import ToggleTaskTimerService


class TestToggleTaskTimerService:
    def test_execute_when_running_then_pauses(self):
        """Test toggling a running task pauses it."""
        mock_repository = create_autospec(TaskRepository)
        task = type('Task', (), {
            'task_id': '1',
            'timer': type('Timer', (), {'is_running': True}),
            'pause_timer': lambda self: None,
            'start_timer': lambda self: None,
        })()
        mock_repository.find_by_id.return_value = task
        service = ToggleTaskTimerService(mock_repository)
        request = ToggleTaskTimerRequest(task_id="1")

        response = service.execute(request)

        assert "paused" in response.message.lower()
        mock_repository.find_by_id.assert_called_once_with("1")
        mock_repository.save.assert_called_once()

    def test_execute_when_paused_then_resumes(self):
        """Test toggling a paused task resumes it."""
        mock_repository = create_autospec(TaskRepository)
        task = type('Task', (), {
            'task_id': '1',
            'timer': type('Timer', (), {'is_running': False}),
            'pause_timer': lambda self: None,
            'start_timer': lambda self: None,
        })()
        mock_repository.find_by_id.return_value = task
        service = ToggleTaskTimerService(mock_repository)
        request = ToggleTaskTimerRequest(task_id="1")

        response = service.execute(request)

        assert "resumed" in response.message.lower()
        mock_repository.find_by_id.assert_called_once_with("1")
        mock_repository.save.assert_called_once()

    def test_execute_task_not_found(self):
        """Test toggling a non-existent task."""
        mock_repository = create_autospec(TaskRepository)
        mock_repository.find_by_id.return_value = None
        service = ToggleTaskTimerService(mock_repository)
        request = ToggleTaskTimerRequest(task_id="999")

        response = service.execute(request)

        assert "not found" in response.message.lower()
        mock_repository.find_by_id.assert_called_once_with("999")
        mock_repository.save.assert_not_called()
