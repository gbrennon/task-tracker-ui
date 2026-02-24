"""Tests for Router navigation system."""

import pytest
from unittest.mock import MagicMock, Mock

from task_tracker_tui.presentation.router import Router, ScreenName


@pytest.mark.unit
class TestScreenName:
    def test_all_screen_names_defined(self) -> None:
        """Test that all screen names are defined."""
        assert hasattr(ScreenName, 'HOME')
        assert hasattr(ScreenName, 'CREATE_TASK')
        assert hasattr(ScreenName, 'TASK_LIST')
        assert hasattr(ScreenName, 'TASK_DETAIL')
        assert hasattr(ScreenName, 'ACTIVE_TASK')
        assert hasattr(ScreenName, 'COMPLETE_TASK')
        assert hasattr(ScreenName, 'TASK_SUMMARY')
    
    def test_screen_name_values(self) -> None:
        """Test screen name enum values."""
        assert ScreenName.HOME.value == "home"
        assert ScreenName.CREATE_TASK.value == "create_task"
        assert ScreenName.TASK_LIST.value == "task_list"
        assert ScreenName.TASK_DETAIL.value == "task_detail"


@pytest.mark.unit
class TestRouter:
    def test_router_init(self) -> None:
        """Test Router initialization."""
        app = MagicMock()
        navigator = MagicMock()
        router = Router(app, navigator)
        
        assert router.app == app
        assert router.navigator == navigator
        assert router._screen_registry == {}
    
    def test_register_screen(self) -> None:
        """Test registering a screen."""
        app = MagicMock()
        navigator = MagicMock()
        router = Router(app, navigator)
        screen_class = MagicMock()
        
        router.register_screen(ScreenName.HOME, screen_class)
        
        assert ScreenName.HOME in router._screen_registry
        assert router._screen_registry[ScreenName.HOME] == screen_class
    
    def test_register_multiple_screens(self) -> None:
        """Test registering multiple screens."""
        app = MagicMock()
        navigator = MagicMock()
        router = Router(app, navigator)
        
        home_screen = MagicMock()
        task_list = MagicMock()
        create_task = MagicMock()
        
        router.register_screen(ScreenName.HOME, home_screen)
        router.register_screen(ScreenName.TASK_LIST, task_list)
        router.register_screen(ScreenName.CREATE_TASK, create_task)
        
        assert len(router._screen_registry) == 3
        assert router._screen_registry[ScreenName.HOME] == home_screen
        assert router._screen_registry[ScreenName.TASK_LIST] == task_list
        assert router._screen_registry[ScreenName.CREATE_TASK] == create_task
    
    def test_navigate_to_without_kwargs(self) -> None:
        """Test navigating to a screen without arguments."""
        app = MagicMock()
        navigator = MagicMock()
        # Mock services on the app
        app.create_task_service = MagicMock()
        app.get_task_service = MagicMock()
        app.get_all_tasks_service = MagicMock()
        app.toggle_task_timer_service = MagicMock()
        app.complete_task_service = MagicMock()
        app.update_task_notes_service = MagicMock()
        
        router = Router(app, navigator)
        
        screen_class = MagicMock()
        screen_instance = MagicMock()
        screen_class.return_value = screen_instance
        
        router.register_screen(ScreenName.HOME, screen_class)
        router.navigate_to(ScreenName.HOME)
        
        # HOME screen should be called with navigator only
        screen_class.assert_called_once()
        call_kwargs = screen_class.call_args[1]
        assert call_kwargs['navigator'] == navigator
        assert 'create_task_service' not in call_kwargs
        assert 'get_task_service' not in call_kwargs
        app.push_screen.assert_called_once_with(screen_instance)
    
    def test_navigate_to_with_kwargs(self) -> None:
        """Test navigating to a screen with arguments."""
        app = MagicMock()
        navigator = MagicMock()
        # Mock services on the app
        app.create_task_service = MagicMock()
        app.get_task_service = MagicMock()
        app.get_all_tasks_service = MagicMock()
        app.toggle_task_timer_service = MagicMock()
        app.complete_task_service = MagicMock()
        app.update_task_notes_service = MagicMock()
        
        router = Router(app, navigator)
        
        screen_class = MagicMock()
        screen_instance = MagicMock()
        screen_class.return_value = screen_instance
        
        router.register_screen(ScreenName.TASK_DETAIL, screen_class)
        router.navigate_to(ScreenName.TASK_DETAIL, task_id="123")
        
        # Screen should be called with navigator, services and kwargs
        screen_class.assert_called_once()
        call_kwargs = screen_class.call_args[1]
        assert call_kwargs['navigator'] == navigator
        assert call_kwargs['task_id'] == "123"
        assert 'get_task_service' in call_kwargs
        assert 'toggle_task_timer_service' not in call_kwargs
        assert 'create_task_service' not in call_kwargs
        app.push_screen.assert_called_once_with(screen_instance)
    
    def test_navigate_to_unknown_screen_raises(self) -> None:
        """Test navigating to unregistered screen raises error."""
        app = MagicMock()
        navigator = MagicMock()
        router = Router(app, navigator)
        
        with pytest.raises(ValueError, match="Unknown screen"):
            router.navigate_to(ScreenName.HOME)
    
    def test_push_screen_alias(self) -> None:
        """Test that push_screen is an alias for navigate_to."""
        app = MagicMock()
        navigator = MagicMock()
        # Mock services on the app
        app.create_task_service = MagicMock()
        app.get_task_service = MagicMock()
        app.get_all_tasks_service = MagicMock()
        app.toggle_task_timer_service = MagicMock()
        app.complete_task_service = MagicMock()
        app.update_task_notes_service = MagicMock()
        
        router = Router(app, navigator)
        
        screen_class = MagicMock()
        screen_instance = MagicMock()
        screen_class.return_value = screen_instance
        
        router.register_screen(ScreenName.HOME, screen_class)
        router.push_screen(ScreenName.HOME, extra="arg")
        
        # Screen should be called with navigator, services and kwargs
        screen_class.assert_called_once()
        call_kwargs = screen_class.call_args[1]
        assert call_kwargs['navigator'] == navigator
        assert call_kwargs['extra'] == "arg"
        assert 'create_task_service' not in call_kwargs
        app.push_screen.assert_called_once_with(screen_instance)
    
    def test_pop_screen(self) -> None:
        """Test popping a screen."""
        app = MagicMock()
        navigator = MagicMock()
        router = Router(app, navigator)
        
        router.pop_screen()
        
        app.pop_screen.assert_called_once()
    
    def test_switch_screen_without_kwargs(self) -> None:
        """Test switching to a screen without arguments."""
        app = MagicMock()
        navigator = MagicMock()
        # Mock services on the app
        app.create_task_service = MagicMock()
        app.get_task_service = MagicMock()
        app.get_all_tasks_service = MagicMock()
        app.toggle_task_timer_service = MagicMock()
        app.complete_task_service = MagicMock()
        app.update_task_notes_service = MagicMock()
        
        router = Router(app, navigator)
        
        screen_class = MagicMock()
        screen_instance = MagicMock()
        screen_class.return_value = screen_instance
        
        router.register_screen(ScreenName.HOME, screen_class)
        router.switch_screen(ScreenName.HOME)
        
        # Screen should be called with navigator and services
        screen_class.assert_called_once()
        call_kwargs = screen_class.call_args[1]
        assert call_kwargs['navigator'] == navigator
        assert 'create_task_service' not in call_kwargs
        app.pop_screen.assert_called_once()
        app.push_screen.assert_called_once_with(screen_instance)
    
    def test_switch_screen_with_kwargs(self) -> None:
        """Test switching to a screen with arguments."""
        app = MagicMock()
        navigator = MagicMock()
        # Mock services on the app
        app.create_task_service = MagicMock()
        app.get_task_service = MagicMock()
        app.get_all_tasks_service = MagicMock()
        app.toggle_task_timer_service = MagicMock()
        app.complete_task_service = MagicMock()
        app.update_task_notes_service = MagicMock()
        
        router = Router(app, navigator)
        
        screen_class = MagicMock()
        screen_instance = MagicMock()
        screen_class.return_value = screen_instance
        
        router.register_screen(ScreenName.TASK_DETAIL, screen_class)
        router.switch_screen(ScreenName.TASK_DETAIL, task_id="456")
        
        # Screen should be called with navigator, services and kwargs
        screen_class.assert_called_once()
        call_kwargs = screen_class.call_args[1]
        assert call_kwargs['navigator'] == navigator
        assert call_kwargs['task_id'] == "456"
        assert 'get_task_service' in call_kwargs
        assert 'toggle_task_timer_service' not in call_kwargs
        assert 'create_task_service' not in call_kwargs
        app.pop_screen.assert_called_once()
        app.push_screen.assert_called_once_with(screen_instance)
    
    def test_switch_screen_handles_pop_error(self) -> None:
        """Test switch_screen handles RuntimeError when popping."""
        app = MagicMock()
        navigator = MagicMock()
        app.pop_screen.side_effect = RuntimeError("No screen to pop")
        router = Router(app, navigator)
        
        screen_class = MagicMock()
        screen_instance = MagicMock()
        screen_class.return_value = screen_instance
        
        router.register_screen(ScreenName.HOME, screen_class)
        # Should not raise even though pop_screen raised RuntimeError
        router.switch_screen(ScreenName.HOME)
        
        app.push_screen.assert_called_once_with(screen_instance)
    
    def test_switch_screen_unknown_screen_raises(self) -> None:
        """Test switch_screen with unknown screen raises error."""
        app = MagicMock()
        navigator = MagicMock()
        router = Router(app, navigator)
        
        with pytest.raises(ValueError, match="Unknown screen"):
            router.switch_screen(ScreenName.HOME)
