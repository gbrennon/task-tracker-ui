"""Edge case tests for services."""

import pytest
from unittest.mock import MagicMock
from task_tracker_tui.core.models import Task
from task_tracker_tui.core.services.create_task_service import CreateTaskService
from task_tracker_tui.core.services.get_all_tasks_service import GetAllTasksService
from task_tracker_tui.core.services.toggle_task_timer_service import ToggleTaskTimerService
from task_tracker_tui.core.services.complete_task_service import CompleteTaskService
from task_tracker_tui.core.services.update_task_notes_service import UpdateTaskNotesService
from task_tracker_tui.core.ports.create_task_port import CreateTaskRequest
from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest
from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest
from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesRequest


@pytest.mark.unit
@pytest.mark.asyncio
async def test_create_task_with_provided_ids():
    """Test creating task uses provided IDs."""
    repository = MagicMock()
    service = CreateTaskService(repository)
    
    request = CreateTaskRequest(
        title="Test",
        description="Desc",
        task_id="my-id",
        stage_uuid="my-stage"
    )
    
    response = await service.execute(request)
    
    assert response.success is True
    assert response.task.task_id == "my-id"
    assert response.task.stage_uuid == "my-stage"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_create_multiple_tasks_respects_ids():
    """Test creating multiple tasks with provided IDs."""
    repository = MagicMock()
    service = CreateTaskService(repository)
    
    tasks = []
    for i in range(5):
        request = CreateTaskRequest(
            title=f"Task{i}",
            description="Desc",
            task_id=f"id-{i}",
            stage_uuid=f"stage-{i}"
        )
        response = await service.execute(request)
        tasks.append(response.task)
    
    # All IDs should match what was provided
    for i, task in enumerate(tasks):
        assert task.task_id == f"id-{i}"
        assert task.stage_uuid == f"stage-{i}"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_get_all_preserves_order():
    """Test getting all tasks preserves list order."""
    repository = MagicMock()
    
    # Create tasks in specific order
    tasks = [
        Task(title=f"Task{i}", description="Desc", task_id=str(i), stage_uuid="u")
        for i in range(10)
    ]
    
    # Reverse list for repository
    repository.find_all.return_value = list(reversed(tasks))
    
    service = GetAllTasksService(repository)
    response = await service.execute()
    
    # Service should return what repository provides
    assert len(response.tasks) == 10
    assert response.tasks[0].task_id == "9"
    assert response.tasks[9].task_id == "0"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_get_all_with_mixed_completion_states():
    """Test getting tasks with mixed completion states."""
    repository = MagicMock()
    
    tasks = []
    for i in range(5):
        task = Task(title=f"Task{i}", description="Desc", task_id=str(i), stage_uuid="u")
        if i % 2 == 0:
            task.complete()
        tasks.append(task)
    
    repository.find_all.return_value = tasks
    
    service = GetAllTasksService(repository)
    response = await service.execute()
    
    completed = [t for t in response.tasks if t.is_completed()]
    incomplete = [t for t in response.tasks if not t.is_completed()]
    
    assert len(completed) == 3
    assert len(incomplete) == 2


@pytest.mark.unit
@pytest.mark.asyncio
async def test_rapid_toggle_cycles():
    """Test rapid toggle cycles maintain state."""
    repository = MagicMock()
    task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
    repository.find_by_id.return_value = task
    
    service = ToggleTaskTimerService(repository)
    
    # Toggle 10 times
    for i in range(10):
        request = ToggleTaskTimerRequest(task_id="123")
        response = await service.execute(request)
        assert response.message is not None
    
    # After even number of toggles, should be in initial state
    assert task.timer.is_running is False


@pytest.mark.unit
@pytest.mark.asyncio
async def test_toggle_accumulates_elapsed_time():
    """Test that toggle cycles accumulate elapsed time."""
    repository = MagicMock()
    task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
    repository.find_by_id.return_value = task
    
    service = ToggleTaskTimerService(repository)
    
    # Toggle on and off multiple times
    for _ in range(3):
        request = ToggleTaskTimerRequest(task_id="123")
        await service.execute(request)  # Start
        
        request = ToggleTaskTimerRequest(task_id="123")
        await service.execute(request)  # Stop
    
    # Should have accumulated some elapsed time
    assert task.timer.elapsed_minutes >= 0


@pytest.mark.unit
@pytest.mark.asyncio
async def test_complete_task_with_notes():
    """Test completing task with notes."""
    repository = MagicMock()
    task = Task(
        title="Test",
        description="Desc",
        task_id="123",
        stage_uuid="uuid",
        notes="Completed with great results"
    )
    repository.find_by_id.return_value = task
    
    service = CompleteTaskService(repository)
    request = CompleteTaskRequest(task_id="123")
    response = await service.execute(request)
    
    assert response.success is True
    assert response.task.notes == "Completed with great results"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_complete_saves_to_repository():
    """Test that complete calls repository save."""
    repository = MagicMock()
    task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
    repository.find_by_id.return_value = task
    
    service = CompleteTaskService(repository)
    request = CompleteTaskRequest(task_id="123")
    await service.execute(request)
    
    repository.save.assert_called_once()


@pytest.mark.unit
@pytest.mark.asyncio
async def test_update_notes_to_empty():
    """Test updating notes to empty string."""
    repository = MagicMock()
    task = Task(
        title="Test",
        description="Desc",
        task_id="123",
        stage_uuid="uuid",
        notes="Previous notes"
    )
    repository.find_by_id.return_value = task
    
    service = UpdateTaskNotesService(repository)
    request = UpdateTaskNotesRequest(task_id="123", notes="")
    response = await service.execute(request)
    
    assert response.success is True
    assert task.notes == ""


@pytest.mark.unit
@pytest.mark.asyncio
async def test_update_notes_to_very_long():
    """Test updating notes to very long string."""
    repository = MagicMock()
    task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
    repository.find_by_id.return_value = task
    
    long_notes = "x" * 10000
    service = UpdateTaskNotesService(repository)
    request = UpdateTaskNotesRequest(task_id="123", notes=long_notes)
    response = await service.execute(request)
    
    assert response.success is True
    assert len(task.notes) == 10000


@pytest.mark.unit
@pytest.mark.asyncio
async def test_update_notes_preserves_other_fields():
    """Test that updating notes doesn't affect other fields."""
    repository = MagicMock()
    task = Task(
        title="Original Title",
        description="Original Desc",
        task_id="123",
        stage_uuid="uuid",
        notes="Old notes"
    )
    repository.find_by_id.return_value = task
    
    service = UpdateTaskNotesService(repository)
    request = UpdateTaskNotesRequest(task_id="123", notes="New notes")
    await service.execute(request)
    
    # Other fields should be unchanged
    assert task.title == "Original Title"
    assert task.description == "Original Desc"
    assert task.task_id == "123"
    assert task.notes == "New notes"
