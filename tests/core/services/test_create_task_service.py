from unittest.mock import create_autospec
import pytest

from task_tracker_tui.core.ports.create_task_port import CreateTaskRequest
from task_tracker_tui.core.ports.task_repository import TaskRepository
from task_tracker_tui.core.services.create_task_service import CreateTaskService


@pytest.mark.asyncio
async def test_create_task_service_execute_success() -> None:
    # Arrange
    mock_repository = create_autospec(TaskRepository)
    service = CreateTaskService(mock_repository)
    request = CreateTaskRequest(
        title="Test Task",
        description="Test Description"
    )

    # Act
    response = await service.execute(request)

    # Assert
    assert response.success is True
    assert response.message == "Task created successfully."
    assert response.task is not None
    assert response.task.title == "Test Task"
    assert response.task.description == "Test Description"
    mock_repository.save.assert_called_once()


@pytest.mark.asyncio
async def test_create_task_service_execute_with_task_id_and_stage_uuid() -> None:
    # Arrange
    mock_repository = create_autospec(TaskRepository)
    service = CreateTaskService(mock_repository)
    request = CreateTaskRequest(
        title="Test Task",
        description="Test Description",
        task_id="task-123",
        stage_uuid="stage-456"
    )

    # Act
    response = await service.execute(request)

    # Assert
    assert response.success is True
    assert response.task is not None
    assert response.task.task_id == "task-123"
    assert response.task.stage_uuid == "stage-456"
    mock_repository.save.assert_called_once()
