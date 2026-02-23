"""Tests for TaskActionBar."""

import pytest
from unittest.mock import MagicMock, Mock

from task_tracker_tui.presentation.components.task_action_bar import TaskActionBar


@pytest.mark.unit
class TestTaskActionBarInit:
    """Test TaskActionBar initialization."""
    
    def test_task_action_bar_init(self):
        """Test TaskActionBar can be initialized."""
        bar = TaskActionBar(task_id="test-task-id")
        assert bar.task_id == "test-task-id"
    
    def test_task_action_bar_init_with_callbacks(self):
        """Test TaskActionBar with callback functions."""
        on_pause = Mock()
        on_complete = Mock()
        on_back = Mock()
        
        bar = TaskActionBar(
            task_id="test-id",
            on_pause_resume=on_pause,
            on_complete=on_complete,
            on_back=on_back
        )
        
        assert bar.on_pause_resume == on_pause
        assert bar.on_complete == on_complete
        assert bar.on_back == on_back
    
    def test_task_action_bar_compose(self):
        """Test TaskActionBar compose creates widgets."""
        bar = TaskActionBar(task_id="test-task-id")
        widgets = list(bar.compose())
        assert len(widgets) > 0


@pytest.mark.unit
class TestTaskActionBarButtonHandlers:
    """Test TaskActionBar button press handlers."""
    
    def test_handle_pause_with_callback(self):
        """Test handle_pause with callback function."""
        on_pause = Mock()
        bar = TaskActionBar(task_id="test-id", on_pause_resume=on_pause)
        
        bar.handle_pause()
        
        on_pause.assert_called_once()
    
    def test_handle_pause_without_callback(self):
        """Test handle_pause without callback function."""
        bar = TaskActionBar(task_id="test-id")
        
        bar.handle_pause()  # Should not raise
    
    def test_handle_complete_with_callback(self):
        """Test handle_complete with callback function."""
        on_complete = Mock()
        bar = TaskActionBar(task_id="test-id", on_complete=on_complete)
        
        bar.handle_complete()
        
        on_complete.assert_called_once()
    
    def test_handle_complete_without_callback(self):
        """Test handle_complete without callback function."""
        bar = TaskActionBar(task_id="test-id")
        
        bar.handle_complete()  # Should not raise
    
    def test_handle_back_with_callback(self):
        """Test handle_back with callback function."""
        on_back = Mock()
        bar = TaskActionBar(task_id="test-id", on_back=on_back)
        
        bar.handle_back()
        
        on_back.assert_called_once()
    
    def test_handle_back_without_callback(self):
        """Test handle_back without callback function."""
        bar = TaskActionBar(task_id="test-id")
        
        bar.handle_back()  # Should not raise
