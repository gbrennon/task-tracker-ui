"""Implementation tests for PresentationNavigator (NavigatorPort contract)."""

from unittest.mock import MagicMock

import pytest

from task_tracker_tui.presentation.navigation.navigator import PresentationNavigator
from task_tracker_tui.presentation.messages import NavigateTo, PopScreen, PushScreen, ExitApp


def _make_navigator() -> tuple[PresentationNavigator, MagicMock]:
    screen = MagicMock()
    return PresentationNavigator(screen), screen


class TestPresentationNavigatorNavigateTo:
    def test_navigate_to_posts_navigate_to_message(self) -> None:
        nav, screen = _make_navigator()
        nav.navigate_to("home")
        screen.post_message.assert_called_once()
        msg = screen.post_message.call_args[0][0]
        assert isinstance(msg, NavigateTo)

    def test_navigate_to_passes_screen_name(self) -> None:
        nav, screen = _make_navigator()
        nav.navigate_to("active_task")
        msg = screen.post_message.call_args[0][0]
        assert msg.screen_name == "active_task"

    def test_navigate_to_passes_kwargs(self) -> None:
        nav, screen = _make_navigator()
        nav.navigate_to("active_task", task_id="abc-123")
        msg = screen.post_message.call_args[0][0]
        assert msg.kwargs.get("task_id") == "abc-123"

    def test_navigate_to_with_multiple_kwargs(self) -> None:
        nav, screen = _make_navigator()
        nav.navigate_to("some_screen", task_id="t1", extra="val")
        msg = screen.post_message.call_args[0][0]
        assert msg.kwargs == {"task_id": "t1", "extra": "val"}


class TestPresentationNavigatorPushModal:
    def test_push_modal_posts_push_screen_message(self) -> None:
        nav, screen = _make_navigator()
        modal = MagicMock()
        nav.push_modal(modal)
        screen.post_message.assert_called_once()
        msg = screen.post_message.call_args[0][0]
        assert isinstance(msg, PushScreen)

    def test_push_modal_passes_screen_reference(self) -> None:
        nav, screen = _make_navigator()
        modal = MagicMock()
        nav.push_modal(modal)
        msg = screen.post_message.call_args[0][0]
        assert msg.screen is modal


class TestPresentationNavigatorPopCurrentScreen:
    def test_pop_current_screen_posts_pop_screen_message(self) -> None:
        nav, screen = _make_navigator()
        nav.pop_current_screen()
        screen.post_message.assert_called_once()
        msg = screen.post_message.call_args[0][0]
        assert isinstance(msg, PopScreen)


class TestPresentationNavigatorExitApplication:
    def test_exit_application_posts_exit_app_message(self) -> None:
        nav, screen = _make_navigator()
        nav.exit_application()
        screen.post_message.assert_called_once()
        msg = screen.post_message.call_args[0][0]
        assert isinstance(msg, ExitApp)


class TestPresentationNavigatorFulfillsPort:
    """Structural tests: PresentationNavigator implements all NavigatorPort methods."""

    def test_has_navigate_to(self) -> None:
        assert callable(getattr(PresentationNavigator, "navigate_to", None))

    def test_has_push_modal(self) -> None:
        assert callable(getattr(PresentationNavigator, "push_modal", None))

    def test_has_pop_current_screen(self) -> None:
        assert callable(getattr(PresentationNavigator, "pop_current_screen", None))

    def test_has_exit_application(self) -> None:
        assert callable(getattr(PresentationNavigator, "exit_application", None))
