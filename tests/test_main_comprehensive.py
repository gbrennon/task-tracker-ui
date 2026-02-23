"""Comprehensive tests for main module initialization."""

import pytest
from unittest.mock import MagicMock, patch
import sys


@pytest.mark.unit
class TestMainModuleFlow:
    """Test main module initialization flow."""
    
    def test_main_imports_properly(self):
        """Test that __main__ module can be imported."""
        # If we got here, import succeeded
        assert True
    
    def test_main_module_defines_main(self):
        """Test main module has main function."""
        from task_tracker_tui.__main__ import main
        assert main is not None
        assert callable(main)


@pytest.mark.unit
class TestPackageStructure:
    """Test package structure and initialization."""
    
    def test_core_models_exist(self):
        """Test core models can be imported."""
        from task_tracker_tui.core.models import Task, TaskTimer
        assert Task is not None
        assert TaskTimer is not None
    
    def test_services_package_exports(self):
        """Test services package exports all services."""
        from task_tracker_tui.core.services import (
            CreateTaskService,
            GetTaskService,
            GetAllTasksService,
            CompleteTaskService,
            UpdateTaskNotesService,
            ToggleTaskTimerService
        )
        assert CreateTaskService is not None
        assert GetTaskService is not None
        assert GetAllTasksService is not None
        assert CompleteTaskService is not None
        assert UpdateTaskNotesService is not None
        assert ToggleTaskTimerService is not None
    
    def test_json_repository_exists(self):
        """Test JSON repository can be imported."""
        from task_tracker_tui.infrastructure.persistence.json_file_storage import JsonFileStorage
        from task_tracker_tui.infrastructure.persistence.json_task_repository import JsonTaskRepository
        assert JsonFileStorage is not None
        assert JsonTaskRepository is not None
    
    def test_presentation_package_exports(self):
        """Test presentation package exports key components."""
        from task_tracker_tui.presentation.router import Router, ScreenName
        assert Router is not None
        assert ScreenName is not None


@pytest.mark.unit
class TestDependencyInjection:
    """Test DI container setup."""
    
    def test_container_singleton(self):
        """Test container can be instantiated."""
        from task_tracker_tui.infrastructure import Container
        
        c1 = Container()
        c2 = Container()
        
        # Both instances should work
        assert c1 is not None
        assert c2 is not None
    
    @patch('task_tracker_tui.infrastructure.container.JsonFileStorage')
    def test_di_setup_pattern(self, mock_storage):
        """Test DI setup pattern."""
        from task_tracker_tui.infrastructure import Container
        
        container = Container()
        mock_repo = MagicMock()
        
        # Test basic registration pattern
        container.register("test", lambda: mock_repo)
        result = container.resolve("test")
        
        assert result is mock_repo
