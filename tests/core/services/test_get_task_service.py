from unittest.mock import create_autospec

from task_tracker_tui.core.ports.get_task_port import GetTaskRequest
from task_tracker_tui.core.ports.task_repository import TaskRepository
from task_tracker_tui.core.services.get_task_service import GetTaskService


class TestGetTaskService:
    def test_execute_returns_task(self):
        """Test getting a task by ID."""
        mock_repository = create_autospec(TaskRepository)
        task = type('Task', (), {'task_id': '1'})()
        mock_repository.find_by_id.return_value = task
        service = GetTaskService(mock_repository)
        request = GetTaskRequest(task_id="1")

        response = service.get_task(request)

        assert response.task is not None
        assert response.task.task_id == "1"
        mock_repository.find_by_id.assert_called_once_with("1")

    def test_execute_returns_none_when_not_found(self):
        """Test getting a non-existent task."""
        mock_repository = create_autospec(TaskRepository)
        mock_repository.find_by_id.return_value = None
        service = GetTaskService(mock_repository)
        request = GetTaskRequest(task_id="999")

        response = service.get_task(request)

        assert response.task is None
        mock_repository.find_by_id.assert_called_once_with("999")
