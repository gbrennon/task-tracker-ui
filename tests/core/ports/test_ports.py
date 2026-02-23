"""Tests for core ports."""

import pytest
from unittest.mock import MagicMock

from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest, CompleteTaskResponse
from task_tracker_tui.core.ports.create_task_port import CreateTaskRequest, CreateTaskResponse
from task_tracker_tui.core.ports.get_all_tasks_port import GetAllTasksResponse
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest, GetTaskResponse
from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest, ToggleTaskTimerResponse
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesRequest, UpdateTaskNotesResponse
from task_tracker_tui.core.models import Task


class TestCompleteTaskPort:
    def test_complete_task_request_creation(self):
        """Test CompleteTaskRequest creation."""
        request = CompleteTaskRequest(task_id="123")
        assert request.task_id == "123"
    
    def test_complete_task_response_creation(self):
        """Test CompleteTaskResponse creation."""
        task = Task(title="Test", description="Test", task_id="123", stage_uuid="uuid")
        response = CompleteTaskResponse(success=True, message="Done", task=task)
        assert response.success is True
        assert response.message == "Done"
        assert response.task.task_id == "123"
    
    def test_complete_task_response_with_none_task(self):
        """Test CompleteTaskResponse with None task."""
        response = CompleteTaskResponse(success=False, message="Not found", task=None)
        assert response.success is False
        assert response.task is None


class TestCreateTaskPort:
    def test_create_task_request_creation(self):
        """Test CreateTaskRequest creation."""
        request = CreateTaskRequest(
            title="Test",
            description="Test desc",
            task_id="123",
            stage_uuid="uuid"
        )
        assert request.title == "Test"
        assert request.description == "Test desc"
        assert request.task_id == "123"
    
    def test_create_task_response_creation(self):
        """Test CreateTaskResponse creation."""
        task = Task(title="Test", description="Test", task_id="123", stage_uuid="uuid")
        response = CreateTaskResponse(success=True, message="Created", task=task)
        assert response.success is True
        assert response.task is not None


class TestGetAllTasksPort:
    def test_get_all_tasks_response_creation(self):
        """Test GetAllTasksResponse creation."""
        task1 = Task(title="Task1", description="Desc1", task_id="1", stage_uuid="u1")
        task2 = Task(title="Task2", description="Desc2", task_id="2", stage_uuid="u2")
        response = GetAllTasksResponse(tasks=[task1, task2])
        assert len(response.tasks) == 2
        assert response.tasks[0].task_id == "1"


class TestGetTaskPort:
    def test_get_task_request_creation(self):
        """Test GetTaskRequest creation."""
        request = GetTaskRequest(task_id="123")
        assert request.task_id == "123"
    
    def test_get_task_response_creation(self):
        """Test GetTaskResponse creation."""
        task = Task(title="Test", description="Test", task_id="123", stage_uuid="uuid")
        response = GetTaskResponse(task=task)
        assert response.task is not None
        assert response.task.task_id == "123"


class TestToggleTaskTimerPort:
    def test_toggle_task_timer_request_creation(self):
        """Test ToggleTaskTimerRequest creation."""
        request = ToggleTaskTimerRequest(task_id="123")
        assert request.task_id == "123"
    
    def test_toggle_task_timer_response_creation(self):
        """Test ToggleTaskTimerResponse creation."""
        response = ToggleTaskTimerResponse(message="Timer toggled")
        assert response.message == "Timer toggled"


class TestUpdateTaskNotesPort:
    def test_update_task_notes_request_creation(self):
        """Test UpdateTaskNotesRequest creation."""
        request = UpdateTaskNotesRequest(task_id="123", notes="Test notes")
        assert request.task_id == "123"
        assert request.notes == "Test notes"
    
    def test_update_task_notes_response_creation(self):
        """Test UpdateTaskNotesResponse creation."""
        response = UpdateTaskNotesResponse(success=True, message="Notes updated")
        assert response.success is True
        assert response.message == "Notes updated"
    
    def test_update_task_notes_request_with_all_fields(self):
        """Test UpdateTaskNotesRequest with all optional fields."""
        request = UpdateTaskNotesRequest(
            task_id="123",
            title="New title",
            description="New description",
            notes="New notes"
        )
        assert request.task_id == "123"
        assert request.title == "New title"
        assert request.description == "New description"
        assert request.notes == "New notes"
