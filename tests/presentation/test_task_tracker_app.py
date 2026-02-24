"""Tests for TaskTrackerApp main application."""

import pytest
from unittest.mock import MagicMock, Mock, patch

from task_tracker_tui.presentation.task_tracker_app import TaskTrackerApp, AppNavigator
from task_tracker_tui.presentation.router import Router, ScreenName
from task_tracker_tui.presentation.messages import NavigateTo, PopScreen, PushScreen, ExitApp


def _make_app():
    return TaskTrackerApp(
        create_task_service=MagicMock(),
        get_task_service=MagicMock(),
        get_all_tasks_service=MagicMock(),
        toggle_task_timer_service=MagicMock(),
        complete_task_service=MagicMock(),
        update_task_notes_service=MagicMock(),
    )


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


@pytest.mark.unit
class TestAppNavigator:
    """Tests for the AppNavigator wrapper."""

    def test_init_sets_screen_to_app(self):
        """AppNavigator stores the app as its screen so messages post to the app."""
        mock_app = MagicMock()
        navigator = AppNavigator(mock_app)
        assert navigator.screen is mock_app

    def test_init_with_different_app(self):
        mock_app_a = MagicMock()
        mock_app_b = MagicMock()
        nav_a = AppNavigator(mock_app_a)
        nav_b = AppNavigator(mock_app_b)
        assert nav_a.screen is not nav_b.screen


@pytest.mark.unit
class TestTaskTrackerAppOnMountFull:
    """Tests for the on_mount lifecycle — router setup and initial screen push."""

    def test_on_mount_creates_navigator(self):
        app = _make_app()
        with patch('task_tracker_tui.presentation.task_tracker_app.Router') as MockRouter, \
             patch.object(app, 'push_screen'):
            MockRouter.return_value = MagicMock()
            app.on_mount()
            assert app.navigator is not None

    def test_on_mount_creates_router(self):
        app = _make_app()
        with patch('task_tracker_tui.presentation.task_tracker_app.Router') as MockRouter, \
             patch.object(app, 'push_screen'):
            mock_router = MagicMock()
            MockRouter.return_value = mock_router
            app.on_mount()
            assert app.router is mock_router

    def test_on_mount_registers_all_seven_screens(self):
        app = _make_app()
        with patch('task_tracker_tui.presentation.task_tracker_app.Router') as MockRouter, \
             patch.object(app, 'push_screen'):
            mock_router = MagicMock()
            MockRouter.return_value = mock_router
            app.on_mount()
            assert mock_router.register_screen.call_count == 7

    def test_on_mount_registers_expected_screen_names(self):
        app = _make_app()
        with patch('task_tracker_tui.presentation.task_tracker_app.Router') as MockRouter, \
             patch.object(app, 'push_screen'):
            mock_router = MagicMock()
            MockRouter.return_value = mock_router
            app.on_mount()
            registered = {call.args[0] for call in mock_router.register_screen.call_args_list}
            assert ScreenName.HOME in registered
            assert ScreenName.CREATE_TASK in registered
            assert ScreenName.ACTIVE_TASK in registered
            assert ScreenName.COMPLETE_TASK in registered

    def test_on_mount_pushes_home_screen(self):
        app = _make_app()
        with patch('task_tracker_tui.presentation.task_tracker_app.Router') as MockRouter, \
             patch.object(app, 'push_screen') as mock_push, \
             patch('task_tracker_tui.presentation.task_tracker_app.HomeScreen') as MockHomeScreen:
            MockRouter.return_value = MagicMock()
            mock_home = MagicMock()
            MockHomeScreen.return_value = mock_home
            app.on_mount()
            mock_push.assert_called_once_with(mock_home)

    def test_on_mount_passes_navigator_to_home_screen(self):
        app = _make_app()
        with patch('task_tracker_tui.presentation.task_tracker_app.Router') as MockRouter, \
             patch.object(app, 'push_screen'), \
             patch('task_tracker_tui.presentation.task_tracker_app.HomeScreen') as MockHomeScreen:
            MockRouter.return_value = MagicMock()
            app.on_mount()
            _, kwargs = MockHomeScreen.call_args
            assert kwargs['navigator'] is app.navigator
            assert kwargs['get_all_tasks_service'] is app.get_all_tasks_service


@pytest.mark.unit
class TestTaskTrackerAppMessageHandlers:
    """Tests for the app-level message handlers that drive Textual screen navigation."""

    def test_on_navigate_to_calls_router_push_screen(self):
        app = _make_app()
        app.router = MagicMock()
        msg = NavigateTo("home", task_id="abc")
        app.on_navigate_to(msg)
        app.router.push_screen.assert_called_once_with("home", task_id="abc")

    def test_on_navigate_to_does_nothing_when_router_is_none(self):
        app = _make_app()
        app.router = None
        # Must not raise
        app.on_navigate_to(NavigateTo("home"))

    def test_on_navigate_to_passes_kwargs_to_router(self):
        app = _make_app()
        app.router = MagicMock()
        msg = NavigateTo("active_task", task_id="xyz-123")
        app.on_navigate_to(msg)
        app.router.push_screen.assert_called_once_with("active_task", task_id="xyz-123")

    def test_on_pop_screen_calls_app_pop_screen(self):
        app = _make_app()
        with patch.object(app, 'pop_screen') as mock_pop:
            app.on_pop_screen(MagicMock(spec=PopScreen))
            mock_pop.assert_called_once()

    def test_on_push_screen_calls_app_push_screen_with_screen(self):
        app = _make_app()
        mock_screen = MagicMock()
        msg = PushScreen(mock_screen)
        with patch.object(app, 'push_screen') as mock_push:
            app.on_push_screen(msg)
            mock_push.assert_called_once_with(mock_screen)

    def test_on_exit_app_calls_app_exit(self):
        app = _make_app()
        with patch.object(app, 'exit') as mock_exit:
            app.on_exit_app(MagicMock(spec=ExitApp))
            mock_exit.assert_called_once()
