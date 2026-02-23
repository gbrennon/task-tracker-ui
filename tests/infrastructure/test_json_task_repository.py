import pytest
import json
import tempfile
from pathlib import Path

from task_tracker_tui.infrastructure.persistence.json_file_storage import JsonFileStorage
from task_tracker_tui.infrastructure.persistence.json_task_repository import JsonTaskRepository
from task_tracker_tui.core.models import Task


class TestJsonTaskRepository:
    def test_save_and_find_by_id(self):
        """Test saving and retrieving a task."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonFileStorage(Path(tmpdir) / "tasks.json")
            repo = JsonTaskRepository(storage)
            
            task = Task(title="Test", description="Test desc", task_id="1", stage_uuid="uuid1")
            repo.save(task)
            
            found = repo.find_by_id("1")
            assert found is not None
            assert found.task_id == "1"

    def test_find_all(self):
        """Test finding all tasks."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonFileStorage(Path(tmpdir) / "tasks.json")
            repo = JsonTaskRepository(storage)
            
            task1 = Task(title="Test1", description="Desc1", task_id="1", stage_uuid="uuid1")
            task2 = Task(title="Test2", description="Desc2", task_id="2", stage_uuid="uuid2")
            repo.save(task1)
            repo.save(task2)
            
            all_tasks = repo.find_all()
            assert len(all_tasks) == 2

    def test_find_by_id_not_found(self):
        """Test finding non-existent task."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonFileStorage(Path(tmpdir) / "tasks.json")
            repo = JsonTaskRepository(storage)
            
            found = repo.find_by_id("999")
            assert found is None

    def test_update_existing_task(self):
        """Test updating an existing task."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonFileStorage(Path(tmpdir) / "tasks.json")
            repo = JsonTaskRepository(storage)
            
            task = Task(title="Original", description="Desc", task_id="1", stage_uuid="uuid1")
            repo.save(task)
            
            # Update the task
            updated_task = Task(title="Updated", description="New desc", task_id="1", stage_uuid="uuid1")
            repo.save(updated_task)
            
            # Verify update
            found = repo.find_by_id("1")
            assert found is not None
            assert found.title == "Updated"
            
            # Verify only one task exists
            all_tasks = repo.find_all()
            assert len(all_tasks) == 1

    def test_delete_task(self):
        """Test deleting a task."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonFileStorage(Path(tmpdir) / "tasks.json")
            repo = JsonTaskRepository(storage)
            
            task1 = Task(title="Test1", description="Desc1", task_id="1", stage_uuid="uuid1")
            task2 = Task(title="Test2", description="Desc2", task_id="2", stage_uuid="uuid2")
            repo.save(task1)
            repo.save(task2)
            
            # Delete first task
            repo.delete("1")
            
            # Verify deletion
            assert repo.find_by_id("1") is None
            assert repo.find_by_id("2") is not None
            assert len(repo.find_all()) == 1

    def test_find_all_sorted_by_creation_date(self):
        """Test that find_all returns tasks sorted by creation date (newest first)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = JsonFileStorage(Path(tmpdir) / "tasks.json")
            repo = JsonTaskRepository(storage)
            
            task1 = Task(title="Test1", description="Desc1", task_id="1", stage_uuid="uuid1")
            repo.save(task1)
            
            task2 = Task(title="Test2", description="Desc2", task_id="2", stage_uuid="uuid2")
            repo.save(task2)
            
            all_tasks = repo.find_all()
            # Newest should be first
            assert all_tasks[0].task_id == "2"
            assert all_tasks[1].task_id == "1"
