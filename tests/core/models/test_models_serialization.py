"""Tests for model serialization and deserialization."""

import pytest
from task_tracker_tui.core.models import Task, TaskTimer


@pytest.mark.unit
class TestTaskSerialization:
    """Comprehensive serialization tests for Task."""
    
    def test_serialization_empty_notes(self):
        """Test serialization with empty notes."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid", notes="")
        serialized = task.to_dict()
        
        assert serialized["notes"] == ""
    
    def test_serialization_long_notes(self):
        """Test serialization with long notes."""
        long_notes = "x" * 5000
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid", notes=long_notes)
        serialized = task.to_dict()
        
        assert len(serialized["notes"]) == 5000
    
    def test_serialization_multiline_notes(self):
        """Test serialization with multiline notes."""
        notes = "Line1\nLine2\nLine3\nLine4"
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid", notes=notes)
        serialized = task.to_dict()
        
        assert "\n" in serialized["notes"]
        assert serialized["notes"].count("\n") == 3
    
    def test_deserialization_empty_notes(self):
        """Test deserialization with empty notes."""
        task_dict = {
            "title": "Test",
            "description": "Desc",
            "task_id": "123",
            "stage_uuid": "uuid",
            "notes": "",
            "created_at": "2024-01-01T00:00:00",
            "is_running": False,
            "elapsed_minutes": 0.0,
            "started_at": None,
            "paused_at": None,
            "completed_at": None
        }
        
        task = Task.from_dict(task_dict)
        assert task.notes == ""
    
    def test_round_trip_preserves_newlines(self):
        """Test round trip preserves newlines in notes."""
        original_notes = "Task:\n- Do this\n- Then that\n- Finally this"
        task1 = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid", notes=original_notes)
        
        serialized = task1.to_dict()
        task2 = Task.from_dict(serialized)
        
        assert task2.notes == original_notes


@pytest.mark.unit
class TestTaskTimerSerialization:
    """Tests for TaskTimer serialization through Task."""
    
    def test_timer_state_in_serialization(self):
        """Test timer state is included in serialization."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.start_timer()
        
        serialized = task.to_dict()
        
        assert serialized["is_running"] is True
        assert "elapsed_minutes" in serialized
        assert serialized["started_at"] is not None
    
    def test_paused_timer_serialization(self):
        """Test paused timer state is serialized."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.start_timer()
        task.pause_timer()
        
        serialized = task.to_dict()
        
        assert serialized["is_running"] is False
        assert serialized["started_at"] is None  # Cleared after pause
        assert serialized["elapsed_minutes"] > 0  # Should have accumulated some time
    
    def test_completed_task_serialization(self):
        """Test completed task state is serialized."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.complete()
        
        serialized = task.to_dict()
        
        assert serialized["completed_at"] is not None
        assert serialized["is_running"] is False


@pytest.mark.unit
class TestTaskBatchSerialization:
    """Tests for batch serialization of tasks."""
    
    def test_serialize_multiple_tasks(self):
        """Test serializing multiple tasks."""
        tasks = [
            Task(title=f"Task{i}", description=f"Desc{i}", task_id=str(i), stage_uuid=f"uuid{i}")
            for i in range(10)
        ]
        
        serialized = [t.to_dict() for t in tasks]
        
        assert len(serialized) == 10
        for i, data in enumerate(serialized):
            assert data["task_id"] == str(i)
            assert data["title"] == f"Task{i}"
    
    def test_deserialize_multiple_tasks(self):
        """Test deserializing multiple tasks."""
        original_tasks = [
            Task(title=f"Task{i}", description=f"Desc{i}", task_id=str(i), stage_uuid=f"uuid{i}")
            for i in range(10)
        ]
        
        serialized = [t.to_dict() for t in original_tasks]
        deserialized = [Task.from_dict(d) for d in serialized]
        
        assert len(deserialized) == 10
        for i, task in enumerate(deserialized):
            assert task.task_id == str(i)
            assert task.title == f"Task{i}"
