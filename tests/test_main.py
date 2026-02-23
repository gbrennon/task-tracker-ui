"""Tests for the main entry point."""

import pytest
from unittest.mock import MagicMock, patch


@pytest.mark.unit
class TestMain:
    """Tests for __main__.py entry point."""

    def test_main_imports(self) -> None:
        """Test that main can be imported."""
        from task_tracker_tui.__main__ import main
        assert callable(main)

    @patch('task_tracker_tui.__main__.TaskTrackerApp')
    @patch('task_tracker_tui.__main__.create_composition_root')
    def test_main_creates_app(
        self,
        mock_create_root: MagicMock,
        mock_app_class: MagicMock
    ) -> None:
        """Test that main creates and runs the app."""
        from task_tracker_tui.__main__ import main
        
        # Setup mocks
        mock_container = MagicMock()
        mock_create_root.return_value = mock_container
        
        mock_repo = MagicMock()
        mock_create_task_service = MagicMock()
        mock_get_task_service = MagicMock()
        mock_get_all_tasks_service = MagicMock()
        mock_toggle_task_timer_service = MagicMock()
        mock_complete_task_service = MagicMock()
        mock_update_task_notes_service = MagicMock()
        
        mock_container.resolve.side_effect = [
            mock_repo,
            mock_create_task_service,
            mock_get_task_service,
            mock_get_all_tasks_service,
            mock_toggle_task_timer_service,
            mock_complete_task_service,
            mock_update_task_notes_service,
        ]
        
        mock_app_instance = MagicMock()
        mock_app_class.return_value = mock_app_instance
        
        # Run main
        main()
        
        # Verify app was created with correct services
        mock_app_class.assert_called_once_with(
            create_task_service=mock_create_task_service,
            get_task_service=mock_get_task_service,
            get_all_tasks_service=mock_get_all_tasks_service,
            toggle_task_timer_service=mock_toggle_task_timer_service,
            complete_task_service=mock_complete_task_service,
            update_task_notes_service=mock_update_task_notes_service,
        )
        
        # Verify app.run was called
        mock_app_instance.run.assert_called_once()

    @patch('task_tracker_tui.__main__.TaskTrackerApp')
    @patch('task_tracker_tui.__main__.create_composition_root')
    def test_main_resolves_all_services(
        self,
        mock_create_root: MagicMock,
        mock_app_class: MagicMock
    ) -> None:
        """Test that main resolves all required services."""
        from task_tracker_tui.__main__ import main
        
        mock_container = MagicMock()
        mock_create_root.return_value = mock_container
        
        # Setup return values for all resolve calls
        mock_container.resolve.side_effect = lambda name: MagicMock()
        
        mock_app_instance = MagicMock()
        mock_app_class.return_value = mock_app_instance
        
        main()
        
        # Verify all services were resolved
        expected_services = [
            "task_repository",
            "create_task_service",
            "get_task_service",
            "get_all_tasks_service",
            "toggle_task_timer_service",
            "complete_task_service",
            "update_task_notes_service",
        ]
        
        assert mock_container.resolve.call_count == len(expected_services)
        calls = mock_container.resolve.call_args_list
        resolved_names = [call[0][0] for call in calls]
        
        for service in expected_services:
            assert service in resolved_names
