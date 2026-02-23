"""Tests for model state transitions and business logic."""

import pytest
from task_tracker_tui.core.models import Task


@pytest.mark.unit
class TestTaskStateTransitions:
    """Test Task state transitions."""
    
    def test_new_task_is_not_completed(self):
        """New task should not be completed."""
        task = Task(title="New", description="New", task_id="1", stage_uuid="u1")
        assert task.is_completed() is False
        assert task.completed_at is None
    
    def test_complete_incomplete_task(self):
        """Complete an incomplete task."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1")
        assert task.is_completed() is False
        
        task.complete()
        assert task.is_completed() is True
        assert task.completed_at is not None
    
    def test_completed_task_cannot_be_incomplete(self):
        """Once completed, task stays completed."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1")
        task.complete()
        
        completed_at = task.completed_at
        
        # No way to uncomplete, only to complete again
        task.complete()
        assert task.completed_at >= completed_at
    
    def test_completing_running_task_stops_timer(self):
        """Completing task stops timer."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1")
        
        task.start_timer()
        assert task.timer.is_running is True
        
        task.complete()
        assert task.is_completed() is True
        assert task.timer.is_running is False
    
    def test_completing_paused_task(self):
        """Complete a paused task."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1")
        
        task.start_timer()
        task.pause_timer()
        assert task.timer.is_running is False
        
        task.complete()
        assert task.is_completed() is True
        assert task.timer.is_running is False


@pytest.mark.unit
class TestTaskTimerTransitions:
    """Test TaskTimer state transitions through Task."""
    
    def test_timer_start_initializes_timestamp(self):
        """Starting timer initializes started_at."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1")
        assert task.timer.started_at is None
        
        task.start_timer()
        assert task.timer.started_at is not None
    
    def test_timer_start_resume_cycle(self):
        """Test start -> pause -> start cycle."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1")
        
        # First start
        task.start_timer()
        assert task.timer.is_running is True
        first_started = task.timer.started_at
        
        # Pause
        task.pause_timer()
        assert task.timer.is_running is False
        elapsed = task.timer.elapsed_minutes
        
        # Start again
        task.start_timer()
        assert task.timer.is_running is True
        assert task.timer.started_at > first_started
        # Elapsed should not reset
        assert task.timer.elapsed_minutes >= elapsed


@pytest.mark.unit
class TestTaskNotesManagement:
    """Test note management in Task."""
    
    def test_initial_notes_empty(self):
        """New task starts with empty notes."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1")
        assert task.notes == ""
    
    def test_notes_with_initialization(self):
        """Task can be initialized with notes."""
        task = Task(
            title="Test",
            description="Desc",
            task_id="1",
            stage_uuid="u1",
            notes="Initial notes"
        )
        assert task.notes == "Initial notes"
    
    def test_notes_persistence_through_dict(self):
        """Notes persist through serialization."""
        notes = "Important: Remember to review carefully"
        task1 = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1", notes=notes)
        
        data = task1.to_dict()
        task2 = Task.from_dict(data)
        
        assert task2.notes == notes


@pytest.mark.unit
class TestTaskIdentification:
    """Test task identification."""
    
    def test_task_id_uniqueness(self):
        """Different tasks can have different IDs."""
        task1 = Task(title="Test1", description="Desc", task_id="id1", stage_uuid="u1")
        task2 = Task(title="Test2", description="Desc", task_id="id2", stage_uuid="u1")
        
        assert task1.task_id != task2.task_id
    
    def test_stage_uuid_tracking(self):
        """Stage UUID is tracked correctly."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="stage-123")
        assert task.stage_uuid == "stage-123"
    
    def test_same_stage_different_tasks(self):
        """Multiple tasks can have same stage."""
        stage = "stage-group-1"
        task1 = Task(title="Task1", description="Desc", task_id="1", stage_uuid=stage)
        task2 = Task(title="Task2", description="Desc", task_id="2", stage_uuid=stage)
        
        assert task1.stage_uuid == task2.stage_uuid
        assert task1.task_id != task2.task_id


@pytest.mark.unit
class TestTaskCompletion:
    """Test completion behavior."""
    
    def test_completion_with_no_timer_activity(self):
        """Can complete task without starting timer."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1")
        assert task.timer.elapsed_minutes == 0.0
        
        task.complete()
        assert task.is_completed() is True
    
    def test_completion_with_elapsed_time(self):
        """Completion captures elapsed time."""
        task = Task(title="Test", description="Desc", task_id="1", stage_uuid="u1")
        
        task.start_timer()
        task.pause_timer()
        elapsed_before = task.timer.elapsed_minutes
        
        task.complete()
        elapsed_after = task.timer.elapsed_minutes
        
        # Elapsed should be preserved
        assert elapsed_after >= elapsed_before
