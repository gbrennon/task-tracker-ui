"""Comprehensive tests for domain models."""

import pytest
from datetime import datetime
from task_tracker_tui.core.models import Task, TaskTimer


@pytest.mark.unit
class TestTaskTimerComprehensive:
    """Comprehensive TaskTimer tests."""
    
    def test_timer_initial_state(self):
        """Test timer initial state."""
        timer = TaskTimer()
        assert timer.is_running is False
        assert timer.elapsed_minutes == 0.0
        assert timer.started_at is None
        assert timer.paused_at is None
    
    def test_timer_start_and_pause(self):
        """Test starting and pausing timer."""
        timer = TaskTimer()
        timer.start()
        assert timer.is_running is True
        assert timer.started_at is not None
        
        timer.pause()
        assert timer.is_running is False
        assert timer.paused_at is not None
    
    def test_timer_with_initial_elapsed(self):
        """Test timer with initial elapsed minutes."""
        timer = TaskTimer(elapsed_minutes=10.5)
        assert timer.elapsed_minutes == 10.5


@pytest.mark.unit
class TestTaskComprehensive:
    """Comprehensive Task tests."""
    
    def test_task_initial_state(self):
        """Test task initial state."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        
        assert task.title == "Test"
        assert task.description == "Desc"
        assert task.task_id == "123"
        assert task.stage_uuid == "uuid"
        assert task.notes == ""
        assert task.completed_at is None
        assert task.is_completed() is False
        assert task.created_at is not None
    
    def test_task_start_timer(self):
        """Test starting task timer."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.start_timer()
        
        assert task.timer.is_running is True
    
    def test_task_pause_timer(self):
        """Test pausing task timer."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.start_timer()
        task.pause_timer()
        
        assert task.timer.is_running is False
    
    def test_task_complete(self):
        """Test completing task."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.start_timer()
        task.complete()
        
        assert task.is_completed() is True
        assert task.completed_at is not None
        assert task.timer.is_running is False
    
    def test_task_serialization(self):
        """Test task serialization to dict."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid", notes="Some notes")
        task_dict = task.to_dict()
        
        assert task_dict["title"] == "Test"
        assert task_dict["description"] == "Desc"
        assert task_dict["task_id"] == "123"
        assert task_dict["stage_uuid"] == "uuid"
        assert task_dict["notes"] == "Some notes"
        assert "created_at" in task_dict
        assert "elapsed_minutes" in task_dict
    
    def test_task_deserialization(self):
        """Test task deserialization from dict."""
        original = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid", notes="Notes")
        task_dict = original.to_dict()
        
        restored = Task.from_dict(task_dict)
        
        assert restored.title == original.title
        assert restored.description == original.description
        assert restored.task_id == original.task_id
        assert restored.stage_uuid == original.stage_uuid
        assert restored.notes == original.notes
    
    def test_task_with_all_fields(self):
        """Test task with all fields populated."""
        notes = "Completed with high quality"
        task = Task(
            title="Review Transcript",
            description="Detailed review of interview transcript",
            task_id="task-001",
            stage_uuid="stage-001",
            notes=notes
        )
        
        assert task.title == "Review Transcript"
        assert task.description == "Detailed review of interview transcript"
        assert task.notes == notes
        assert task.task_id == "task-001"
        assert task.stage_uuid == "stage-001"
    
    def test_task_complete_stops_timer(self):
        """Test that completing task stops the timer."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.start_timer()
        
        assert task.timer.is_running is True
        
        task.complete()
        
        assert task.timer.is_running is False
        assert task.is_completed() is True
    
    def test_task_completion_sets_timestamp(self):
        """Test that completing task sets completed_at timestamp."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        
        before_complete = datetime.now()
        task.complete()
        after_complete = datetime.now()
        
        assert task.completed_at is not None
        assert before_complete <= task.completed_at <= after_complete
    
    def test_task_serialization_with_timer_state(self):
        """Test task serialization preserves timer state."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        task.start_timer()
        
        task_dict = task.to_dict()
        
        assert task_dict["is_running"] is True
        assert "elapsed_minutes" in task_dict
        assert "started_at" in task_dict
