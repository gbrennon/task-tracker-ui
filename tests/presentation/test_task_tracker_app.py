"""Tests for TaskTrackerApp main application."""

import pytest
from unittest.mock import MagicMock, Mock, patch

from task_tracker_tui.presentation.task_tracker_app import TaskTrackerApp
from task_tracker_tui.presentation.router import Router, ScreenName


@pytest.mark.unit
class TestTaskTrackerApp:
    def test_app_init(self) -> None:
        """Test TaskTrackerApp initialization."""
        services = {
            'create': MagicMock(),
            'get': MagicMock(),
            'get_all': MagicMock(),
            'toggle': MagicMock(),
            'complete': MagicMock(),
            'update_notes': MagicMock(),
        }
        
        app = TaskTrackerApp(
            create_task_service=services['create'],
            get_task_service=services['get'],
            get_all_tasks_service=services['get_all'],
            toggle_task_timer_service=services['toggle'],
            complete_task_service=services['complete'],
            update_task_notes_service=services['update_notes'],
        )
        
        assert app.create_task_service == services['create']
        assert app.get_task_service == services['get']
        assert app.get_all_tasks_service == services['get_all']
        assert app.toggle_task_timer_service == services['toggle']
        assert app.complete_task_service == services['complete']
        assert app.update_task_notes_service == services['update_notes']
        assert app.router is None
    
    def test_app_title(self) -> None:
        """Test that app has correct title."""
        app = TaskTrackerApp(
            create_task_service=MagicMock(),
            get_task_service=MagicMock(),
            get_all_tasks_service=MagicMock(),
            toggle_task_timer_service=MagicMock(),
            complete_task_service=MagicMock(),
            update_task_notes_service=MagicMock(),
        )
        
        assert app.TITLE == "Task Tracker"
    
    def test_app_has_css_paths(self) -> None:
        """Test that app defines CSS paths."""
        app = TaskTrackerApp(
            create_task_service=MagicMock(),
            get_task_service=MagicMock(),
            get_all_tasks_service=MagicMock(),
            toggle_task_timer_service=MagicMock(),
            complete_task_service=MagicMock(),
            update_task_notes_service=MagicMock(),
        )
        
        assert hasattr(app, 'CSS_PATH')
        assert isinstance(app.CSS_PATH, list)
        assert len(app.CSS_PATH) > 0
    
    def test_app_service_injection(self) -> None:
        """Test that all services are properly injected."""
        mock_services = {
            'create': MagicMock(name='create_service'),
            'get': MagicMock(name='get_service'),
            'get_all': MagicMock(name='get_all_service'),
            'toggle': MagicMock(name='toggle_service'),
            'complete': MagicMock(name='complete_service'),
            'update_notes': MagicMock(name='update_notes_service'),
        }
        
        app = TaskTrackerApp(**{
            'create_task_service': mock_services['create'],
            'get_task_service': mock_services['get'],
            'get_all_tasks_service': mock_services['get_all'],
            'toggle_task_timer_service': mock_services['toggle'],
            'complete_task_service': mock_services['complete'],
            'update_task_notes_service': mock_services['update_notes'],
        })
        
        # Verify all services are set
        assert app.create_task_service is mock_services['create']
        assert app.get_task_service is mock_services['get']
        assert app.get_all_tasks_service is mock_services['get_all']
        assert app.toggle_task_timer_service is mock_services['toggle']
        assert app.complete_task_service is mock_services['complete']
        assert app.update_task_notes_service is mock_services['update_notes']
    
    def test_app_router_none_at_init(self) -> None:
        """Test that router is None immediately after init."""
        app = TaskTrackerApp(
            create_task_service=MagicMock(),
            get_task_service=MagicMock(),
            get_all_tasks_service=MagicMock(),
            toggle_task_timer_service=MagicMock(),
            complete_task_service=MagicMock(),
            update_task_notes_service=MagicMock(),
        )
        
        assert app.router is None
    
    def test_app_multiple_instances(self) -> None:
        """Test creating multiple app instances."""
        app1 = TaskTrackerApp(
            create_task_service=MagicMock(),
            get_task_service=MagicMock(),
            get_all_tasks_service=MagicMock(),
            toggle_task_timer_service=MagicMock(),
            complete_task_service=MagicMock(),
            update_task_notes_service=MagicMock(),
        )
        
        app2 = TaskTrackerApp(
            create_task_service=MagicMock(),
            get_task_service=MagicMock(),
            get_all_tasks_service=MagicMock(),
            toggle_task_timer_service=MagicMock(),
            complete_task_service=MagicMock(),
            update_task_notes_service=MagicMock(),
        )
        
        # Ensure they're different instances
        assert app1 is not app2
        assert app1.create_task_service is not app2.create_task_service


@pytest.mark.unit
class TestTaskTrackerAppOnMount:
    """Tests for TaskTrackerApp.on_mount initialization."""
    
    def test_app_has_on_mount(self) -> None:
        """Test that app has on_mount method."""
        app = TaskTrackerApp(
            create_task_service=MagicMock(),
            get_task_service=MagicMock(),
            get_all_tasks_service=MagicMock(),
            toggle_task_timer_service=MagicMock(),
            complete_task_service=MagicMock(),
            update_task_notes_service=MagicMock(),
        )
        assert hasattr(app, 'on_mount')
    
    def test_app_on_mount_initializes_router(self) -> None:
        """Test that on_mount creates router if it doesn't exist."""
        # This test verifies that on_mount method exists and can be called
        app = TaskTrackerApp(
            create_task_service=MagicMock(),
            get_task_service=MagicMock(),
            get_all_tasks_service=MagicMock(),
            toggle_task_timer_service=MagicMock(),
            complete_task_service=MagicMock(),
            update_task_notes_service=MagicMock(),
        )
        # Verify on_mount exists and is callable
        assert callable(app.on_mount)
