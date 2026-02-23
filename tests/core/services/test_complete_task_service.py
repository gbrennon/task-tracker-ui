from unittest.mock import create_autospec

from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest
from task_tracker_tui.core.ports.task_repository import TaskRepository
from task_tracker_tui.core.services.complete_task_service import CompleteTaskService


class TestCompleteTaskService:
    def test_complete_task_service_execute_success(self):
        """Test completing a task successfully."""
        mock_repository = create_autospec(TaskRepository)
        task = type('Task', (), {
            'task_id': '1',
            'complete': lambda self: setattr(self, 'completed_at', 'done')
        })()
        mock_repository.find_by_id.return_value = task
        service = CompleteTaskService(mock_repository)
        request = CompleteTaskRequest(task_id="1")

        response = service.execute(request)

        assert response.success is True
        assert "completed successfully" in response.message
        mock_repository.find_by_id.assert_called_once_with("1")
        mock_repository.save.assert_called_once()

    def test_complete_task_service_execute_task_not_found(self):
        """Test completing a task that doesn't exist."""
        mock_repository = create_autospec(TaskRepository)
        mock_repository.find_by_id.return_value = None
        service = CompleteTaskService(mock_repository)
        request = CompleteTaskRequest(task_id="999")

        response = service.execute(request)

        assert response.success is False
        assert "not found" in response.message
        mock_repository.find_by_id.assert_called_once_with("999")
        mock_repository.save.assert_not_called()
