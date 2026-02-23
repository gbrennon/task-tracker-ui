from unittest.mock import create_autospec

from task_tracker_tui.core.ports.task_repository import TaskRepository
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesRequest
from task_tracker_tui.core.services.update_task_notes_service import UpdateTaskNotesService


class TestUpdateTaskNotesService:
    def test_execute_updates_notes_successfully(self):
        """Test updating task notes successfully."""
        mock_repository = create_autospec(TaskRepository)
        task = type('Task', (), {'task_id': '1', 'notes': ''})()
        mock_repository.find_by_id.return_value = task
        service = UpdateTaskNotesService(mock_repository)
        request = UpdateTaskNotesRequest(task_id="1", notes="New notes")

        response = service.execute(request)

        assert response.success is True
        assert "updated successfully" in response.message
        mock_repository.find_by_id.assert_called_once_with("1")
        mock_repository.save.assert_called_once()

    def test_execute_task_not_found(self):
        """Test updating notes for non-existent task."""
        mock_repository = create_autospec(TaskRepository)
        mock_repository.find_by_id.return_value = None
        service = UpdateTaskNotesService(mock_repository)
        request = UpdateTaskNotesRequest(task_id="999", notes="Notes")

        response = service.execute(request)

        assert response.success is False
        assert "not found" in response.message
        mock_repository.find_by_id.assert_called_once_with("999")
        mock_repository.save.assert_not_called()
