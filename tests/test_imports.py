"""Test that all modules can be imported successfully."""

import pytest


@pytest.mark.unit
class TestAllImports:
    """Test importing all modules."""
    
    def test_import_core_models(self) -> None:
        """Test importing core models."""
        from task_tracker_tui.core.models import Task, TaskTimer
        assert Task is not None
        assert TaskTimer is not None
    
    def test_import_core_services(self) -> None:
        """Test importing core services."""
        from task_tracker_tui.core.services import (
            CreateTaskService,
            GetTaskService,
            GetAllTasksService,
            ToggleTaskTimerService,
            CompleteTaskService,
            UpdateTaskNotesService,
        )
        assert CreateTaskService is not None
        assert GetTaskService is not None
        assert GetAllTasksService is not None
        assert ToggleTaskTimerService is not None
        assert CompleteTaskService is not None
        assert UpdateTaskNotesService is not None
    
    def test_import_core_ports_protocols(self) -> None:
        """Test importing core ports."""
        from task_tracker_tui.core.ports.task_repository import TaskRepository
        from task_tracker_tui.core.ports.complete_task_port import CompleteTaskRequest, CompleteTaskResponse
        from task_tracker_tui.core.ports.create_task_port import CreateTaskRequest, CreateTaskResponse
        from task_tracker_tui.core.ports.get_task_port import GetTaskRequest, GetTaskResponse
        from task_tracker_tui.core.ports.get_all_tasks_port import GetAllTasksResponse
        from task_tracker_tui.core.ports.update_task_notes_port import UpdateTaskNotesRequest, UpdateTaskNotesResponse
        from task_tracker_tui.core.ports.toggle_task_timer_port import ToggleTaskTimerRequest, ToggleTaskTimerResponse
        
        assert TaskRepository is not None
        assert CompleteTaskRequest is not None
        assert CreateTaskRequest is not None
        assert GetTaskRequest is not None
        assert GetAllTasksResponse is not None
    
    def test_import_infrastructure(self) -> None:
        """Test importing infrastructure modules."""
        from task_tracker_tui.infrastructure.persistence.json_file_storage import JsonFileStorage
        from task_tracker_tui.infrastructure.persistence.json_task_repository import JsonTaskRepository
        
        assert JsonFileStorage is not None
        assert JsonTaskRepository is not None
    
    def test_import_presentation(self) -> None:
        """Test importing presentation modules."""
        from task_tracker_tui.presentation.router import Router, ScreenName
        from task_tracker_tui.infrastructure import Container, create_composition_root
        from task_tracker_tui.presentation.task_tracker_app import TaskTrackerApp
        
        assert Router is not None
        assert ScreenName is not None
        assert Container is not None
        assert create_composition_root is not None
        assert TaskTrackerApp is not None
    
    def test_import_presentation_components(self) -> None:
        """Test importing presentation components."""
        from task_tracker_tui.presentation.components.common_confirm import CommonConfirm
        from task_tracker_tui.presentation.components.confirm_dialog import ConfirmDialog
        from task_tracker_tui.presentation.components.task_action_bar import TaskActionBar
        from task_tracker_tui.presentation.components.task_timer_widget import TaskTimerWidget
        
        assert CommonConfirm is not None
        assert ConfirmDialog is not None
        assert TaskActionBar is not None
        assert TaskTimerWidget is not None
    
    def test_import_presentation_screens(self) -> None:
        """Test importing presentation screens."""
        from task_tracker_tui.presentation.screens.home_screen import HomeScreen
        from task_tracker_tui.presentation.screens.create_task_screen import CreateTaskScreen
        from task_tracker_tui.presentation.screens.task_list_screen import TaskListScreen
        from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen
        from task_tracker_tui.presentation.screens.active_task_screen import ActiveTaskScreen
        from task_tracker_tui.presentation.screens.complete_task_screen import CompleteTaskScreen
        from task_tracker_tui.presentation.screens.task_summary_screen import TaskSummaryScreen
        
        assert HomeScreen is not None
        assert CreateTaskScreen is not None
        assert TaskListScreen is not None
        assert TaskDetailScreen is not None
        assert ActiveTaskScreen is not None
        assert CompleteTaskScreen is not None
        assert TaskSummaryScreen is not None
    
    def test_import_main(self) -> None:
        """Test importing main entry point."""
        from task_tracker_tui import main
        assert callable(main)


@pytest.mark.unit
class TestScreenNameEnum:
    """Test ScreenName enum."""
    
    def test_screen_name_enum_members(self) -> None:
        """Test all ScreenName enum members."""
        from task_tracker_tui.presentation.router import ScreenName
        
        assert ScreenName.HOME.value == "home"
        assert ScreenName.CREATE_TASK.value == "create_task"
        assert ScreenName.TASK_LIST.value == "task_list"
        assert ScreenName.TASK_DETAIL.value == "task_detail"
        assert ScreenName.ACTIVE_TASK.value == "active_task"
        assert ScreenName.COMPLETE_TASK.value == "complete_task"
        assert ScreenName.TASK_SUMMARY.value == "task_summary"
    
    def test_screen_name_enum_count(self) -> None:
        """Test that all 7 screens are defined."""
        from task_tracker_tui.presentation.router import ScreenName
        
        screen_names = list(ScreenName)
        assert len(screen_names) == 7
