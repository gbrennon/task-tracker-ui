import pytest
import json
from pathlib import Path

from task_tracker_tui.infrastructure.persistence.json_file_storage import JsonFileStorage
from task_tracker_tui.infrastructure.persistence.json_task_repository import JsonTaskRepository
from task_tracker_tui.core.models import Task


class TestJsonTaskRepository:
    @pytest.mark.asyncio
    async def test_save_and_find_by_id(self, temp_json_file: Path) -> None:
        """Test saving and retrieving a task."""
        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)
        
        task = Task(title="Test", description="Test desc", task_id="1", stage_uuid="uuid1")
        await repo.save(task)
        
        found = await repo.find_by_id("1")
        assert found is not None
        assert found.task_id == "1"

    @pytest.mark.asyncio
    async def test_find_all(self, temp_json_file: Path) -> None:
        """Test finding all tasks."""
        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)
        
        task1 = Task(title="Test1", description="Desc1", task_id="1", stage_uuid="uuid1")
        task2 = Task(title="Test2", description="Desc2", task_id="2", stage_uuid="uuid2")
        await repo.save(task1)
        await repo.save(task2)
        
        all_tasks = await repo.find_all()
        assert len(all_tasks) == 2

    @pytest.mark.asyncio
    async def test_find_by_id_not_found(self, temp_json_file: Path) -> None:
        """Test finding non-existent task."""
        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)
        
        found = await repo.find_by_id("999")
        assert found is None

    @pytest.mark.asyncio
    async def test_update_existing_task(self, temp_json_file: Path) -> None:
        """Test updating an existing task."""
        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)
        
        task = Task(title="Original", description="Desc", task_id="1", stage_uuid="uuid1")
        await repo.save(task)
        
        # Update the task
        updated_task = Task(title="Updated", description="New desc", task_id="1", stage_uuid="uuid1")
        await repo.save(updated_task)
        
        # Verify update
        found = await repo.find_by_id("1")
        assert found is not None
        assert found.title == "Updated"
        
        # Verify only one task exists
        all_tasks = await repo.find_all()
        assert len(all_tasks) == 1

    @pytest.mark.asyncio
    async def test_delete_task(self, temp_json_file: Path) -> None:
        """Test deleting a task."""
        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)
        
        task1 = Task(title="Test1", description="Desc1", task_id="1", stage_uuid="uuid1")
        task2 = Task(title="Test2", description="Desc2", task_id="2", stage_uuid="uuid2")
        await repo.save(task1)
        await repo.save(task2)
        
        # Delete first task
        await repo.delete("1")
        
        # Verify deletion
        assert await repo.find_by_id("1") is None
        assert await repo.find_by_id("2") is not None
        assert len(await repo.find_all()) == 1

    @pytest.mark.asyncio
    async def test_find_all_sorted_by_creation_date(self, temp_json_file: Path) -> None:
        """Test that find_all returns tasks sorted by creation date (newest first)."""
        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)
        
        task1 = Task(title="Test1", description="Desc1", task_id="1", stage_uuid="uuid1")
        await repo.save(task1)
        
        task2 = Task(title="Test2", description="Desc2", task_id="2", stage_uuid="uuid2")
        await repo.save(task2)
        
        all_tasks = await repo.find_all()
        # Newest should be first
        assert all_tasks[0].task_id == "2"
        assert all_tasks[1].task_id == "1"

    @pytest.mark.asyncio
    async def test_find_all_empty_repository(self, temp_json_file: Path) -> None:
        """Test find_all on an empty repository returns empty list."""
        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)

        all_tasks = await repo.find_all()
        assert all_tasks == []

    @pytest.mark.asyncio
    async def test_delete_non_existent_task_is_noop(self, temp_json_file: Path) -> None:
        """Test deleting a task that does not exist raises no error."""
        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)

        task = Task(title="Keep", description="Desc", task_id="1", stage_uuid="uuid1")
        await repo.save(task)

        await repo.delete("does-not-exist")

        all_tasks = await repo.find_all()
        assert len(all_tasks) == 1

    @pytest.mark.asyncio
    async def test_load_all_tasks_handles_legacy_dict_format(self, temp_json_file: Path) -> None:
        """Test _load_all_tasks handles old dict-keyed storage format."""
        import json
        task = Task(title="Legacy", description="Desc", task_id="legacy-1", stage_uuid="u")
        legacy_data = {"legacy-1": task.to_dict()}
        temp_json_file.write_text(json.dumps(legacy_data))

        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)

        all_tasks = await repo.find_all()
        assert len(all_tasks) == 1
        assert all_tasks[0].task_id == "legacy-1"

    @pytest.mark.asyncio
    async def test_load_all_tasks_handles_null_storage(self, temp_json_file: Path) -> None:
        """Test _load_all_tasks returns empty list when storage is null/empty."""
        import json
        temp_json_file.write_text(json.dumps(None))

        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)

        all_tasks = await repo.find_all()
        assert all_tasks == []

    @pytest.mark.asyncio
    async def test_save_preserves_notes(self, temp_json_file: Path) -> None:
        """Test that saving a task preserves its notes field."""
        storage = JsonFileStorage(temp_json_file)
        repo = JsonTaskRepository(storage)

        task = Task(title="With notes", description="Desc", task_id="n1", stage_uuid="u", notes="important note")
        await repo.save(task)

        found = await repo.find_by_id("n1")
        assert found is not None
        assert found.notes == "important note"
