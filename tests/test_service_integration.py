"""Integration tests for services workflow."""

import pytest
from unittest.mock import MagicMock, patch
from task_tracker_tui.core.models import Task
from task_tracker_tui.core.services.create_task_service import CreateTaskService
from task_tracker_tui.core.services.get_task_service import GetTaskService
from task_tracker_tui.core.services.toggle_task_timer_service import ToggleTaskTimerService
from task_tracker_tui.core.services.complete_task_service import CompleteTaskService
from task_tracker_tui.core.ports.create_task_port import CreateTaskRequest
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest
from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest
from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest


@pytest.mark.unit
class TestTaskWorkflow:
    """Test complete task workflow."""
    
    def test_create_and_retrieve_task(self):
        """Test creating and retrieving a task."""
        repository = MagicMock()
        created_task = None
        
        def save_task(task):
            nonlocal created_task
            created_task = task
        
        repository.save.side_effect = save_task
        
        create_service = CreateTaskService(repository)
        request = CreateTaskRequest(title="New Task", description="Description")
        response = create_service.execute(request)
        
        assert response.success is True
        assert created_task is not None
        
        # Now retrieve it
        repository.find_by_id.return_value = created_task
        get_service = GetTaskService(repository)
        get_request = GetTaskRequest(task_id=created_task.task_id)
        get_response = get_service.get_task(get_request)
        
        assert get_response.task is not None
        assert get_response.task.title == "New Task"
    
    def test_toggle_and_complete_task(self):
        """Test toggling timer and completing task."""
        repository = MagicMock()
        
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        repository.find_by_id.return_value = task
        
        # Toggle timer
        toggle_service = ToggleTaskTimerService(repository)
        toggle_request = ToggleTaskTimerRequest(task_id="123")
        toggle_response = toggle_service.execute(toggle_request)
        
        assert toggle_response.message is not None
        assert task.timer.is_running is True
        
        # Complete task
        complete_service = CompleteTaskService(repository)
        complete_request = CompleteTaskRequest(task_id="123")
        complete_response = complete_service.execute(complete_request)
        
        assert complete_response.success is True
        assert task.is_completed() is True
        assert task.timer.is_running is False
    
    def test_multiple_toggle_cycles(self):
        """Test multiple timer toggle cycles."""
        repository = MagicMock()
        
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        repository.find_by_id.return_value = task
        
        toggle_service = ToggleTaskTimerService(repository)
        
        # Multiple toggle cycles
        for i in range(3):
            request = ToggleTaskTimerRequest(task_id="123")
            response = toggle_service.execute(request)
            
            assert response.message is not None
            
            # Toggle back
            request = ToggleTaskTimerRequest(task_id="123")
            response = toggle_service.execute(request)
            
            assert response.message is not None


@pytest.mark.unit
class TestServiceErrorHandling:
    """Test service error handling."""
    
    def test_create_service_with_minimal_data(self):
        """Test creating service with minimal data."""
        repository = MagicMock()
        service = CreateTaskService(repository)
        
        request = CreateTaskRequest(title="Task", description="Desc")
        response = service.execute(request)
        
        assert response.success is True
        assert response.task is not None
    
    def test_get_service_returns_none_for_missing(self):
        """Test get service returns None for missing task."""
        repository = MagicMock()
        repository.find_by_id.return_value = None
        
        service = GetTaskService(repository)
        request = GetTaskRequest(task_id="missing")
        response = service.get_task(request)
        
        assert response.task is None
    
    def test_toggle_service_with_missing_task(self):
        """Test toggle service with missing task."""
        repository = MagicMock()
        repository.find_by_id.return_value = None
        
        service = ToggleTaskTimerService(repository)
        request = ToggleTaskTimerRequest(task_id="missing")
        response = service.execute(request)
        
        assert "not found" in response.message.lower()


@pytest.mark.unit
class TestServicePersistence:
    """Test service persistence integration."""
    
    def test_service_calls_repository_save(self):
        """Test that service calls repository save."""
        repository = MagicMock()
        service = CreateTaskService(repository)
        
        request = CreateTaskRequest(title="Task", description="Desc")
        service.execute(request)
        
        # Should have called save
        repository.save.assert_called_once()
    
    def test_service_calls_repository_find(self):
        """Test that service calls repository find."""
        repository = MagicMock()
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        repository.find_by_id.return_value = task
        
        service = GetTaskService(repository)
        request = GetTaskRequest(task_id="123")
        service.get_task(request)
        
        repository.find_by_id.assert_called_once_with("123")
