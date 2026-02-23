"""Comprehensive service tests with edge cases and error conditions."""

import pytest
from datetime import datetime
from unittest.mock import MagicMock, Mock

from task_tracker_tui.core.models import Task, TaskTimer
from task_tracker_tui.core.services.create_task_service import CreateTaskService
from task_tracker_tui.core.services.get_task_service import GetTaskService
from task_tracker_tui.core.services.get_all_tasks_service import GetAllTasksService
from task_tracker_tui.core.services.toggle_task_timer_service import ToggleTaskTimerService
from task_tracker_tui.core.services.complete_task_service import CompleteTaskService
from task_tracker_tui.core.services.update_task_notes_service import UpdateTaskNotesService
from task_tracker_tui.core.ports.create_task_port import CreateTaskRequest
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest
from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest
from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesRequest


@pytest.mark.unit
class TestCreateTaskServiceEdgeCases:
    """Edge cases for CreateTaskService."""
    
    def test_create_task_with_all_fields(self):
        """Test creating task with all optional fields."""
        repository = MagicMock()
        service = CreateTaskService(repository)
        
        request = CreateTaskRequest(
            title="Complete task",
            description="Full description",
            task_id="task-123",
            stage_uuid="stage-456"
        )
        
        response = service.execute(request)
        assert response.success is True
        assert response.task is not None
        assert response.task.title == "Complete task"
        assert response.task.description == "Full description"
        repository.save.assert_called_once()
    
    def test_create_task_minimal(self):
        """Test creating task with minimal fields."""
        repository = MagicMock()
        service = CreateTaskService(repository)
        
        request = CreateTaskRequest(title="Task", description="Desc")
        response = service.execute(request)
        
        assert response.success is True
        assert response.task is not None
        assert response.task.title == "Task"


@pytest.mark.unit
class TestToggleTaskTimerServiceEdgeCases:
    """Edge cases for ToggleTaskTimerService."""
    
    def test_toggle_timer_when_running_pauses(self):
        """Test toggling when timer is running pauses it."""
        repository = MagicMock()
        service = ToggleTaskTimerService(repository)
        
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.start_timer()
        assert task.timer.is_running is True
        
        repository.find_by_id.return_value = task
        request = ToggleTaskTimerRequest(task_id="123")
        response = service.execute(request)
        
        assert response.message is not None
        assert "paused" in response.message.lower()
        repository.save.assert_called_once()
    
    def test_toggle_timer_when_paused_resumes(self):
        """Test toggling when timer is paused resumes it."""
        repository = MagicMock()
        service = ToggleTaskTimerService(repository)
        
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        # Timer starts paused
        assert task.timer.is_running is False
        
        repository.find_by_id.return_value = task
        request = ToggleTaskTimerRequest(task_id="123")
        response = service.execute(request)
        
        assert response.message is not None
        assert "resumed" in response.message.lower()
    
    def test_toggle_timer_nonexistent_task(self):
        """Test toggling timer for nonexistent task."""
        repository = MagicMock()
        repository.find_by_id.return_value = None
        service = ToggleTaskTimerService(repository)
        
        request = ToggleTaskTimerRequest(task_id="nonexistent")
        response = service.execute(request)
        
        assert "not found" in response.message.lower()


@pytest.mark.unit
class TestCompleteTaskServiceEdgeCases:
    """Edge cases for CompleteTaskService."""
    
    def test_complete_already_completed_task(self):
        """Test completing an already completed task."""
        repository = MagicMock()
        service = CompleteTaskService(repository)
        
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.complete()
        assert task.is_completed() is True
        
        repository.find_by_id.return_value = task
        request = CompleteTaskRequest(task_id="123")
        response = service.execute(request)
        
        assert response.success is True
        assert response.task.is_completed() is True
    
    def test_complete_task_stops_timer(self):
        """Test that completing task stops the timer."""
        repository = MagicMock()
        service = CompleteTaskService(repository)
        
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.start_timer()
        assert task.timer.is_running is True
        
        repository.find_by_id.return_value = task
        request = CompleteTaskRequest(task_id="123")
        response = service.execute(request)
        
        assert response.task.timer.is_running is False


@pytest.mark.unit
class TestUpdateTaskNotesServiceEdgeCases:
    """Edge cases for UpdateTaskNotesService."""
    
    def test_update_notes_only(self):
        """Test updating only notes."""
        repository = MagicMock()
        service = UpdateTaskNotesService(repository)
        
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        repository.find_by_id.return_value = task
        
        request = UpdateTaskNotesRequest(task_id="123", notes="New notes")
        response = service.execute(request)
        
        assert response.success is True
        repository.save.assert_called_once()
    
    def test_update_nonexistent_task(self):
        """Test updating nonexistent task."""
        repository = MagicMock()
        repository.find_by_id.return_value = None
        service = UpdateTaskNotesService(repository)
        
        request = UpdateTaskNotesRequest(task_id="nonexistent", notes="Notes")
        response = service.execute(request)
        
        assert response.success is False
        assert "not found" in response.message.lower()


@pytest.mark.unit
class TestGetAllTasksServiceEdgeCases:
    """Edge cases for GetAllTasksService."""
    
    def test_get_all_empty_repository(self):
        """Test getting all tasks from empty repository."""
        repository = MagicMock()
        repository.find_all.return_value = []
        service = GetAllTasksService(repository)
        
        response = service.execute()
        
        assert response.tasks == []
        repository.find_all.assert_called_once()
    
    def test_get_all_multiple_tasks(self):
        """Test getting multiple tasks."""
        repository = MagicMock()
        tasks = [
            Task(title="Task1", description="Desc1", task_id="1", stage_uuid="u1"),
            Task(title="Task2", description="Desc2", task_id="2", stage_uuid="u2"),
            Task(title="Task3", description="Desc3", task_id="3", stage_uuid="u3"),
        ]
        repository.find_all.return_value = tasks
        service = GetAllTasksService(repository)
        
        response = service.execute()
        
        assert len(response.tasks) == 3
        assert response.tasks[0].title == "Task1"
        assert response.tasks[2].title == "Task3"


@pytest.mark.unit
class TestGetTaskServiceEdgeCases:
    """Edge cases for GetTaskService."""
    
    def test_get_existing_task(self):
        """Test getting an existing task."""
        repository = MagicMock()
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        repository.find_by_id.return_value = task
        service = GetTaskService(repository)
        
        request = GetTaskRequest(task_id="123")
        response = service.get_task(request)
        
        assert response.task is not None
        assert response.task.task_id == "123"
        repository.find_by_id.assert_called_with("123")
    
    def test_get_nonexistent_task(self):
        """Test getting a nonexistent task."""
        repository = MagicMock()
        repository.find_by_id.return_value = None
        service = GetTaskService(repository)
        
        request = GetTaskRequest(task_id="nonexistent")
        response = service.get_task(request)
        
        assert response.task is None
        repository.find_by_id.assert_called_with("nonexistent")
