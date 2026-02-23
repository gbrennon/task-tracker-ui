"""Edge case tests for core models."""

import pytest
from datetime import datetime, timedelta
from task_tracker_tui.core.models import Task, TaskTimer


@pytest.mark.unit
class TestTaskTimerEdgeCases:
    """Edge case tests for TaskTimer."""
    
    def test_timer_rapid_start_stop(self):
        """Test rapid start/stop cycles."""
        timer = TaskTimer()
        
        for _ in range(5):
            timer.start()
            assert timer.is_running is True
            timer.pause()
            assert timer.is_running is False
    
    def test_timer_pause_without_start(self):
        """Test pausing timer that was never started."""
        timer = TaskTimer()
        timer.pause()
        
        assert timer.is_running is False
    
    def test_timer_with_very_large_elapsed(self):
        """Test timer with very large elapsed time."""
        timer = TaskTimer(elapsed_minutes=999999.9999)
        
        assert timer.elapsed_minutes == 999999.9999
        formatted = timer.format_elapsed()
        assert "999999" in formatted
    
    def test_timer_with_negative_elapsed(self):
        """Test timer handles negative elapsed."""
        timer = TaskTimer(elapsed_minutes=-10.5)
        assert timer.elapsed_minutes == -10.5
    
    def test_timer_format_elapsed_precision(self):
        """Test format_elapsed has correct precision."""
        timer = TaskTimer(elapsed_minutes=12.3456789)
        formatted = timer.format_elapsed()
        
        # Should have 4 decimal places as per implementation
        assert "12.34" in formatted


@pytest.mark.unit
class TestTaskEdgeCases:
    """Edge case tests for Task."""
    
    def test_task_with_empty_strings(self):
        """Test task with empty string fields."""
        task = Task(title="", description="", task_id="", stage_uuid="")
        
        assert task.title == ""
        assert task.description == ""
    
    def test_task_with_very_long_strings(self):
        """Test task with very long strings."""
        long_title = "x" * 10000
        long_desc = "y" * 10000
        
        task = Task(title=long_title, description=long_desc, task_id="123", stage_uuid="uuid")
        
        assert len(task.title) == 10000
        assert len(task.description) == 10000
    
    def test_task_with_special_characters(self):
        """Test task with special characters."""
        special_title = "!@#$%^&*()_+-=[]{}|;':\",./<>?"
        special_desc = "Line1\nLine2\tTabbed"
        
        task = Task(title=special_title, description=special_desc, task_id="123", stage_uuid="uuid")
        
        assert task.title == special_title
        assert task.description == special_desc
    
    def test_task_unicode_characters(self):
        """Test task with unicode characters."""
        task = Task(
            title="Café ☕ 中文 🎉",
            description="Über öpëñ 日本語",
            task_id="123",
            stage_uuid="uuid"
        )
        
        assert "Café" in task.title
        assert "中文" in task.title
        assert "Über" in task.description
    
    def test_task_multiple_completions(self):
        """Test completing task multiple times."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        
        task.complete()
        first_completion = task.completed_at
        
        # Complete again
        task.complete()
        second_completion = task.completed_at
        
        # Second completion should have later timestamp
        assert second_completion >= first_completion
    
    def test_task_serialization_preserves_all_data(self):
        """Test serialization round-trip preserves all data."""
        original = Task(
            title="Test Task",
            description="A comprehensive test task",
            task_id="task-uuid-123",
            stage_uuid="stage-uuid-456",
            notes="Important notes about this task"
        )
        
        # Serialize and deserialize
        data = original.to_dict()
        restored = Task.from_dict(data)
        
        # Verify all fields match
        assert restored.title == original.title
        assert restored.description == original.description
        assert restored.task_id == original.task_id
        assert restored.stage_uuid == original.stage_uuid
        assert restored.notes == original.notes
        assert restored.created_at == original.created_at
    
    def test_task_timer_reference(self):
        """Test that task timer reference is maintained."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        timer_ref = task.timer
        
        # Should be same object
        assert task.timer is timer_ref
        
        # Modifications should be visible
        timer_ref.start()
        assert task.timer.is_running is True
    
    def test_task_with_newlines_in_notes(self):
        """Test task with newlines in notes."""
        notes = "Line 1\nLine 2\nLine 3"
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid", notes=notes)
        
        assert task.notes == notes
        assert "\n" in task.notes
    
    def test_task_is_completed_immediately_after_completion(self):
        """Test is_completed() returns correct value immediately."""
        task = Task(title="Test", description="Desc", task_id="123", stage_uuid="uuid")
        
        assert task.is_completed() is False
        
        task.complete()
        
        assert task.is_completed() is True
