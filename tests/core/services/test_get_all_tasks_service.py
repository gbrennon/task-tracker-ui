import pytest
from unittest.mock import Mock, AsyncMock
from task_tracker_tui.core.services.get_all_tasks_service import GetAllTasksService
from task_tracker_tui.core.models import Task


@pytest.mark.asyncio
async def test_get_all_tasks_service_execute():
    # Arrange
    mock_repository = AsyncMock()
    tasks = [
        Task(title="Task 1", description="Description 1", task_id="1", stage_uuid="uuid1"),
        Task(title="Task 2", description="Description 2", task_id="2", stage_uuid="uuid2")
    ]
    mock_repository.find_all.return_value = tasks
    service = GetAllTasksService(mock_repository)

    # Act
    response = await service.execute()

    # Assert
    assert response.tasks == tasks
    mock_repository.find_all.assert_called_once()


@pytest.mark.asyncio
async def test_get_all_tasks_service_execute_empty():
    # Arrange
    mock_repository = AsyncMock()
    mock_repository.find_all.return_value = []
    service = GetAllTasksService(mock_repository)

    # Act
    response = await service.execute()

    # Assert
    assert response.tasks == []
    mock_repository.find_all.assert_called_once()
