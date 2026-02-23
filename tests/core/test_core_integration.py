"""Core layer integration tests."""

import pytest
from unittest.mock import AsyncMock
from task_tracker_tui.core.models import Task, TaskTimer
from task_tracker_tui.core.services import (
    CreateTaskService,
    GetTaskService,
    GetAllTasksService,
    CompleteTaskService,
    UpdateTaskNotesService,
    ToggleTaskTimerService
)
from task_tracker_tui.core.ports.create_task_port import CreateTaskRequest
from task_tracker_tui.core.ports.get_task_port import GetTaskRequest
from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest
from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesRequest


@pytest.mark.unit
class TestFullTaskLifecycle:
    """Test a full task lifecycle through all services."""
    
    @pytest.mark.asyncio
    async def test_create_list_and_retrieve(self) -> None:
        """Test creating, listing, and retrieving tasks."""
        repository = AsyncMock()
        all_tasks: list[Task] = []
        
        async def save_task(task: Task) -> None:
            # Check if task exists
            for i, t in enumerate(all_tasks):
                if t.task_id == task.task_id:
                    all_tasks[i] = task
                    return
            all_tasks.append(task)
        
        repository.save.side_effect = save_task
        repository.find_all.return_value = all_tasks
        
        # Create service
        create_service = CreateTaskService(repository)
        request = CreateTaskRequest(title="Task1", description="Desc1", task_id="1", stage_uuid="s1")
        response1 = await create_service.execute(request)
        
        request = CreateTaskRequest(title="Task2", description="Desc2", task_id="2", stage_uuid="s2")
        response2 = await create_service.execute(request)
        
        # Get all
        get_all_service = GetAllTasksService(repository)
        all_response = await get_all_service.execute()
        
        assert len(all_response.tasks) == 2


@pytest.mark.unit
class TestConcurrentTaskOperations:
    """Test operations on multiple tasks simultaneously."""
    
    def test_multiple_timers_independent(self) -> None:
        """Test that multiple task timers work independently."""
        task1 = Task(title="Task1", description="Desc1", task_id="1", stage_uuid="s1")
        task2 = Task(title="Task2", description="Desc2", task_id="2", stage_uuid="s2")
        
        # Start task1
        task1.start_timer()
        assert task1.timer.is_running is True
        assert task2.timer.is_running is False
        
        # Start task2
        task2.start_timer()
        assert task1.timer.is_running is True
        assert task2.timer.is_running is True
        
        # Pause task1
        task1.pause_timer()
        assert task1.timer.is_running is False
        assert task2.timer.is_running is True
    
    def test_completing_one_doesnt_affect_other(self) -> None:
        """Test completing one task doesn't affect others."""
        task1 = Task(title="Task1", description="Desc1", task_id="1", stage_uuid="s1")
        task2 = Task(title="Task2", description="Desc2", task_id="2", stage_uuid="s2")
        
        task1.complete()
        
        assert task1.is_completed() is True
        assert task2.is_completed() is False


@pytest.mark.unit
class TestDataIntegrity:
    """Test data integrity across operations."""
    
    def test_task_modifications_dont_affect_copies(self) -> None:
        """Test that modifying one task doesn't affect copies."""
        original = Task(title="Test", description="Desc", task_id="1", stage_uuid="s1", notes="orig")
        
        # Serialize and deserialize
        data = original.to_dict()
        copy = Task.from_dict(data)
        
        # Modify copy
        copy.notes = "modified"
        copy.start_timer()
        
        # Original should be unaffected
        assert original.notes == "orig"
        assert original.timer.is_running is False
    
    @pytest.mark.asyncio
    async def test_service_preserves_data_fidelity(self) -> None:
        """Test services preserve data through operations."""
        repository = AsyncMock()
        original_notes = "Complex: Multi-line\nNotes\nWith\nContent"
        
        task = Task(
            title="Original Title",
            description="Original Description",
            task_id="id-123",
            stage_uuid="stage-456",
            notes=original_notes
        )
        
        repository.find_by_id.return_value = task
        
        # Update notes
        service = UpdateTaskNotesService(repository)
        request = UpdateTaskNotesRequest(task_id="id-123", notes="New notes")
        await service.execute(request)
        
        # Verify other data unchanged
        assert task.title == "Original Title"
        assert task.description == "Original Description"
        assert task.task_id == "id-123"
        assert task.stage_uuid == "stage-456"


@pytest.mark.unit
class TestErrorRecovery:
    """Test error recovery scenarios."""
    
    @pytest.mark.asyncio
    async def test_get_all_with_corrupted_data(self) -> None:
        """Test GetAllTasksService handles various task states."""
        repository = AsyncMock()
        
        # Mix of normal and edge case tasks
        task1 = Task(title="Normal", description="Desc", task_id="1", stage_uuid="s1")
        task2 = Task(title="", description="", task_id="2", stage_uuid="s2")  # Empty
        task3 = Task(title="x" * 1000, description="y" * 1000, task_id="3", stage_uuid="s3")  # Large
        
        task1.complete()
        task3.start_timer()
        
        repository.find_all.return_value = [task1, task2, task3]
        
        service = GetAllTasksService(repository)
        response = await service.execute()
        
        assert len(response.tasks) == 3
        assert response.tasks[0].is_completed() is True
        assert response.tasks[1].title == ""
        assert len(response.tasks[2].title) == 1000


@pytest.mark.unit
class TestTimerAccuracy:
    """Test timer behavior and state tracking."""
    
    def test_elapsed_time_accumulates(self) -> None:
        """Test that elapsed time accumulates correctly."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="s1")
        
        # Simulate multiple work sessions
        for _ in range(3):
            task.start_timer()
            initial_elapsed = task.timer.elapsed_minutes
            task.pause_timer()
            # After pause, elapsed should be >= initial
            assert task.timer.elapsed_minutes >= initial_elapsed
    
    def test_completion_freezes_timer(self) -> None:
        """Test that completion stops timer."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="s1")
        
        task.start_timer()
        assert task.timer.is_running is True
        
        task.complete()
        
        assert task.timer.is_running is False
        assert task.is_completed() is True
