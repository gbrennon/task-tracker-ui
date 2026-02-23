"""Tests for TaskRepository port (abstract protocol)."""

import pytest
from unittest.mock import MagicMock
from typing import List, Optional

from task_tracker_tui.core.models import Task
from task_tracker_tui.core.ports.task_repository import TaskRepository


class ConcreteTaskRepository:
    """Concrete implementation of TaskRepository for testing."""
    
    def __init__(self):
        self.tasks = {}
    
    def save(self, task: Task) -> None:
        """Save a task."""
        self.tasks[task.task_id] = task
    
    def find_by_id(self, task_id: str) -> Optional[Task]:
        """Find a task by ID."""
        return self.tasks.get(task_id)
    
    def find_all(self) -> List[Task]:
        """Find all tasks."""
        return list(self.tasks.values())
    
    def delete(self, task_id: str) -> None:
        """Delete a task."""
        self.tasks.pop(task_id, None)


class TestTaskRepository:
    def test_task_repository_protocol_has_save(self):
        """Test TaskRepository has save method signature."""
        assert hasattr(TaskRepository, 'save')
    
    def test_task_repository_protocol_has_find_by_id(self):
        """Test TaskRepository has find_by_id method signature."""
        assert hasattr(TaskRepository, 'find_by_id')
    
    def test_task_repository_protocol_has_find_all(self):
        """Test TaskRepository has find_all method signature."""
        assert hasattr(TaskRepository, 'find_all')
    
    def test_task_repository_protocol_has_delete(self):
        """Test TaskRepository has delete method signature."""
        assert hasattr(TaskRepository, 'delete')
    
    def test_concrete_repository_implements_protocol(self):
        """Test that concrete implementation works with protocol."""
        repo = ConcreteTaskRepository()
        task = Task(title="Test", description="Test", task_id="1", stage_uuid="uuid1")
        
        repo.save(task)
        assert repo.find_by_id("1") is not None
        assert len(repo.find_all()) == 1
        
        repo.delete("1")
        assert repo.find_by_id("1") is None
