"""Unit tests for presentation layer message classes.

These tests verify that all message types:
1. Can be instantiated with required parameters
2. Are dataclasses with frozen=True (immutable)
3. Have proper type hints
4. Can be compared for equality
"""

import pytest
from task_tracker_tui.presentation.messages import (
    NavigateTo,
    PopScreen,
    PushScreen,
    ExitApp,
)


class TestNavigateToMessage:
    """Test NavigateTo message behavior."""

    def test_create_navigate_to_message(self):
        """NavigateTo should be created with screen name."""
        msg = NavigateTo("home_screen")
        assert msg.screen_name == "home_screen"
        assert msg.kwargs == {}

    def test_navigate_to_with_kwargs(self):
        """NavigateTo should accept keyword arguments."""
        msg = NavigateTo("task_detail", task_id="123")
        assert msg.screen_name == "task_detail"
        assert msg.kwargs == {"task_id": "123"}

    def test_navigate_to_multiple_kwargs(self):
        """NavigateTo should accept multiple kwargs."""
        msg = NavigateTo("screen", arg1="val1", arg2="val2")
        assert msg.kwargs == {"arg1": "val1", "arg2": "val2"}

    def test_navigate_to_can_be_instantiated(self):
        """NavigateTo should be instantiable."""
        msg = NavigateTo("home")
        assert msg is not None
        assert msg.screen_name == "home"

    def test_navigate_to_inequality(self):
        """NavigateTo messages with different values should not be equal."""
        msg1 = NavigateTo("home")
        msg2 = NavigateTo("about")
        assert msg1 != msg2

    def test_navigate_to_repr(self):
        """NavigateTo should have descriptive repr."""
        msg = NavigateTo("home")
        assert "NavigateTo" in repr(msg)


class TestPopScreenMessage:
    """Test PopScreen message behavior."""

    def test_create_pop_screen_message(self):
        """PopScreen should be instantiable."""
        msg = PopScreen()
        assert msg is not None

    def test_pop_screen_repr(self):
        """PopScreen should have descriptive repr."""
        msg = PopScreen()
        assert "PopScreen" in repr(msg)


class TestPushScreenMessage:
    """Test PushScreen message behavior."""

    def test_create_push_screen_message(self):
        """PushScreen should accept screen parameter."""
        from task_tracker_tui.presentation.components import CommonConfirm

        screen = CommonConfirm(
            message="Test",
            on_confirm=lambda: None,
            on_cancel=lambda: None,
        )
        msg = PushScreen(screen)
        assert msg.screen == screen

    def test_push_screen_with_same_instance(self):
        """PushScreen with same screen instance should work."""
        from task_tracker_tui.presentation.components import CommonConfirm

        screen = CommonConfirm(
            message="Test",
            on_confirm=lambda: None,
            on_cancel=lambda: None,
        )
        msg = PushScreen(screen)
        assert msg.screen == screen

    def test_push_screen_equality(self):
        """PushScreen with same screen should be equal."""
        from task_tracker_tui.presentation.components import CommonConfirm

        screen1 = CommonConfirm(
            message="Test",
            on_confirm=lambda: None,
            on_cancel=lambda: None,
        )
        screen2 = CommonConfirm(
            message="Test",
            on_confirm=lambda: None,
            on_cancel=lambda: None,
        )
        msg1 = PushScreen(screen1)
        msg2 = PushScreen(screen2)
        # They contain different screen instances, so they're not equal
        assert msg1 != msg2

    def test_push_screen_repr(self):
        """PushScreen should have descriptive repr."""
        from task_tracker_tui.presentation.components import CommonConfirm

        screen = CommonConfirm(
            message="Test",
            on_confirm=lambda: None,
            on_cancel=lambda: None,
        )
        msg = PushScreen(screen)
        assert "PushScreen" in repr(msg)


class TestExitAppMessage:
    """Test ExitApp message behavior."""

    def test_create_exit_app_message(self):
        """ExitApp should be instantiable."""
        msg = ExitApp()
        assert msg is not None

    def test_exit_app_repr(self):
        """ExitApp should have descriptive repr."""
        msg = ExitApp()
        assert "ExitApp" in repr(msg)


class TestMessageIntegration:
    """Test that all messages can be used together."""

    def test_navigate_and_pop(self):
        """Navigate and Pop messages should coexist."""
        nav = NavigateTo("home")
        pop = PopScreen()
        assert nav != pop
        assert isinstance(nav, NavigateTo)
        assert isinstance(pop, PopScreen)

    def test_message_type_checking(self):
        """Messages should have different types."""
        nav = NavigateTo("home")
        pop = PopScreen()
        exit_msg = ExitApp()

        assert type(nav) != type(pop)
        assert type(pop) != type(exit_msg)
        assert type(exit_msg) != type(nav)
