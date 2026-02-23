"""Tests for port protocol definitions."""

import pytest
from typing import get_type_hints

from task_tracker_tui.core.ports.complete_task_port import CompleteTaskPort, CompleteTaskRequest, CompleteTaskResponse
from task_tracker_tui.core.ports.create_task_port import CreateTaskPort, CreateTaskRequest, CreateTaskResponse
from task_tracker_tui.core.ports.get_all_tasks_port import GetAllTasksPort, GetAllTasksResponse
from task_tracker_tui.core.ports.get_task_port import GetTaskPort, GetTaskRequest, GetTaskResponse
from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerPort, ToggleTaskTimerRequest, ToggleTaskTimerResponse
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesPort, UpdateTaskNotesRequest, UpdateTaskNotesResponse
from task_tracker_tui.core.ports.task_repository import TaskRepository
from task_tracker_tui.core.models import Task


@pytest.mark.unit
class TestPortProtocols:
    """Test port protocol definitions and structure."""
    
    def test_complete_task_port_protocol_exists(self):
        """Test CompleteTaskPort protocol is defined."""
        assert CompleteTaskPort is not None
        assert hasattr(CompleteTaskPort, 'execute')
    
    def test_create_task_port_protocol_exists(self):
        """Test CreateTaskPort protocol is defined."""
        assert CreateTaskPort is not None
        assert hasattr(CreateTaskPort, 'execute')
    
    def test_get_all_tasks_port_protocol_exists(self):
        """Test GetAllTasksPort protocol is defined."""
        assert GetAllTasksPort is not None
        assert hasattr(GetAllTasksPort, 'execute')
    
    def test_get_task_port_protocol_exists(self):
        """Test GetTaskPort protocol is defined."""
        assert GetTaskPort is not None
        # Note: GetTaskService implements get_task, not execute
    
    def test_toggle_task_timer_port_protocol_exists(self):
        """Test ToggleTaskTimerPort protocol is defined."""
        assert ToggleTaskTimerPort is not None
        assert hasattr(ToggleTaskTimerPort, 'execute')
    
    def test_update_task_notes_port_protocol_exists(self):
        """Test UpdateTaskNotesPort protocol is defined."""
        assert UpdateTaskNotesPort is not None
        assert hasattr(UpdateTaskNotesPort, 'execute')
    
    def test_task_repository_protocol_exists(self):
        """Test TaskRepository protocol is defined."""
        assert TaskRepository is not None
        assert hasattr(TaskRepository, 'find_by_id')
        assert hasattr(TaskRepository, 'save')
        assert hasattr(TaskRepository, 'find_all')
        assert hasattr(TaskRepository, 'delete')


@pytest.mark.unit
class TestRequestDataclasses:
    """Test request dataclass definitions."""
    
    def test_complete_task_request_structure(self):
        """Test CompleteTaskRequest has correct structure."""
        request = CompleteTaskRequest(task_id="123")
        assert request.task_id == "123"
    
    def test_create_task_request_structure(self):
        """Test CreateTaskRequest has correct structure."""
        request = CreateTaskRequest(
            title="Test",
            description="Desc",
            task_id="123",
            stage_uuid="uuid"
        )
        assert request.title == "Test"
        assert request.description == "Desc"
        assert request.task_id == "123"
        assert request.stage_uuid == "uuid"
    
    def test_get_task_request_structure(self):
        """Test GetTaskRequest has correct structure."""
        request = GetTaskRequest(task_id="123")
        assert request.task_id == "123"
    
    def test_toggle_task_timer_request_structure(self):
        """Test ToggleTaskTimerRequest has correct structure."""
        request = ToggleTaskTimerRequest(task_id="123")
        assert request.task_id == "123"
    
    def test_update_task_notes_request_structure(self):
        """Test UpdateTaskNotesRequest has correct structure."""
        request = UpdateTaskNotesRequest(task_id="123", notes="Notes")
        assert request.task_id == "123"
        assert request.notes == "Notes"


@pytest.mark.unit
class TestResponseDataclasses:
    """Test response dataclass definitions."""
    
    def test_complete_task_response_structure(self):
        """Test CompleteTaskResponse has correct structure."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        response = CompleteTaskResponse(
            success=True,
            message="Completed",
            task=task
        )
        assert response.success is True
        assert response.message == "Completed"
        assert response.task == task
    
    def test_create_task_response_structure(self):
        """Test CreateTaskResponse has correct structure."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        response = CreateTaskResponse(
            success=True,
            message="Created",
            task=task
        )
        assert response.success is True
        assert response.message == "Created"
        assert response.task == task
    
    def test_get_all_tasks_response_structure(self):
        """Test GetAllTasksResponse has correct structure."""
        tasks = [
            Task(title=f"Task{i}", description="Desc", task_id=str(i), stage_uuid="uuid")
            for i in range(3)
        ]
        response = GetAllTasksResponse(tasks=tasks)
        assert len(response.tasks) == 3
        assert response.tasks[0].title == "Task0"
    
    def test_get_task_response_structure(self):
        """Test GetTaskResponse has correct structure."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        response = GetTaskResponse(task=task)
        assert response.task == task
    
    def test_toggle_task_timer_response_structure(self):
        """Test ToggleTaskTimerResponse has correct structure."""
        response = ToggleTaskTimerResponse(message="Toggled")
        assert response.message == "Toggled"
    
    def test_update_task_notes_response_structure(self):
        """Test UpdateTaskNotesResponse has correct structure."""
        response = UpdateTaskNotesResponse(success=True, message="Updated")
        assert response.success is True
        assert response.message == "Updated"


@pytest.mark.unit
class TestDataclassDefaults:
    """Test dataclass default values."""
    
    def test_complete_task_response_task_defaults_to_none(self):
        """Test CompleteTaskResponse task defaults to None."""
        response = CompleteTaskResponse(success=True, message="Done")
        assert response.task is None
    
    def test_create_task_response_task_defaults_to_none(self):
        """Test CreateTaskResponse task defaults to None."""
        response = CreateTaskResponse(success=True, message="Created")
        assert response.task is None
    
    def test_create_task_request_ids_optional(self):
        """Test CreateTaskRequest IDs are optional."""
        request = CreateTaskRequest(title="Test", description="Desc")
        assert request.task_id is None
        assert request.stage_uuid is None
