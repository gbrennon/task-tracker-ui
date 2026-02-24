"""Tests for the ScreenMessenger mixin (deprecated but still in use).

The ScreenMessenger mixin is deprecated in favor of dependency injection via
ScreenMessengerService. However, it's still used by existing screens. These tests
ensure the mixin works correctly.
"""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from task_tracker_tui.presentation.mixins import ScreenMessenger
from task_tracker_tui.presentation.messages import NavigateTo, PopScreen, PushScreen, ExitApp


class ConcreteScreenMessenger(ScreenMessenger):
    """Concrete class for testing the mixin."""

    def __init__(self):
        self.posted_messages = []

    def post_message(self, message):
        """Mock implementation that stores messages."""
        self.posted_messages.append(message)


class TestScreenMessengerMixin:
    """Test ScreenMessenger mixin behavior."""

    def test_mixin_has_post_message(self):
        """ScreenMessenger mixin should require post_message method."""
        screen = ConcreteScreenMessenger()
        assert hasattr(screen, "post_message")
        assert callable(screen.post_message)

    def test_navigate_to_posts_message(self):
        """navigate_to should post NavigateTo message."""
        screen = ConcreteScreenMessenger()
        screen.navigate_to("home_screen")

        assert len(screen.posted_messages) == 1
        msg = screen.posted_messages[0]
        assert isinstance(msg, NavigateTo)
        assert msg.screen_name == "home_screen"

    def test_navigate_to_with_kwargs(self):
        """navigate_to should pass kwargs to NavigateTo."""
        screen = ConcreteScreenMessenger()
        screen.navigate_to("task_detail", task_id="123", stage="review")

        msg = screen.posted_messages[0]
        assert msg.kwargs == {"task_id": "123", "stage": "review"}

    def test_push_modal_posts_push_screen(self):
        """push_modal should post PushScreen message."""
        screen = ConcreteScreenMessenger()
        mock_modal = MagicMock()

        screen.push_modal(mock_modal)

        assert len(screen.posted_messages) == 1
        msg = screen.posted_messages[0]
        assert isinstance(msg, PushScreen)
        assert msg.screen == mock_modal

    def test_pop_current_screen_posts_pop_screen(self):
        """pop_current_screen should post PopScreen message."""
        screen = ConcreteScreenMessenger()
        screen.pop_current_screen()

        assert len(screen.posted_messages) == 1
        msg = screen.posted_messages[0]
        assert isinstance(msg, PopScreen)

    def test_exit_application_posts_exit_app(self):
        """exit_application should post ExitApp message."""
        screen = ConcreteScreenMessenger()
        screen.exit_application()

        assert len(screen.posted_messages) == 1
        msg = screen.posted_messages[0]
        assert isinstance(msg, ExitApp)

    def test_multiple_messages_in_sequence(self):
        """Should be able to post multiple messages."""
        screen = ConcreteScreenMessenger()

        screen.navigate_to("home")
        screen.push_modal(MagicMock())
        screen.pop_current_screen()
        screen.exit_application()

        assert len(screen.posted_messages) == 4
        assert isinstance(screen.posted_messages[0], NavigateTo)
        assert isinstance(screen.posted_messages[1], PushScreen)
        assert isinstance(screen.posted_messages[2], PopScreen)
        assert isinstance(screen.posted_messages[3], ExitApp)

    def test_mixin_methods_return_none(self):
        """Mixin methods should return None."""
        screen = ConcreteScreenMessenger()

        result_nav = screen.navigate_to("home")
        result_modal = screen.push_modal(MagicMock())
        result_pop = screen.pop_current_screen()
        result_exit = screen.exit_application()

        assert result_nav is None
        assert result_modal is None
        assert result_pop is None
        assert result_exit is None


class TestScreenMessengerIntegration:
    """Test ScreenMessenger mixin with real screen behavior."""

    def test_mixin_can_be_used_with_actual_screen(self):
        """Mixin should work when screen implements post_message."""
        class MockTextualScreen(ScreenMessenger):
            def __init__(self):
                self.messages = []

            def post_message(self, message):
                self.messages.append(message)

        screen = MockTextualScreen()

        # Should be able to use mixin methods
        screen.navigate_to("task_list")
        screen.push_modal(MagicMock())

        assert len(screen.messages) == 2
        assert isinstance(screen.messages[0], NavigateTo)
        assert isinstance(screen.messages[1], PushScreen)

    def test_all_screen_messenger_methods_exist(self):
        """ScreenMessenger should have all expected methods."""
        screen = ConcreteScreenMessenger()

        expected_methods = ["navigate_to", "push_modal", "pop_current_screen", "exit_application"]
        for method_name in expected_methods:
            assert hasattr(screen, method_name), f"Missing method: {method_name}"
            assert callable(getattr(screen, method_name)), f"Not callable: {method_name}"


class TestScreenMessengerEdgeCases:
    """Test edge cases and special scenarios."""

    def test_navigate_to_with_empty_kwargs(self):
        """navigate_to should work with no extra kwargs."""
        screen = ConcreteScreenMessenger()
        screen.navigate_to("home")

        msg = screen.posted_messages[0]
        assert msg.kwargs == {}

    def test_navigate_to_with_special_characters(self):
        """navigate_to should handle special characters in kwargs."""
        screen = ConcreteScreenMessenger()
        screen.navigate_to("screen", param="value-with-dashes", param2="value_with_underscores")

        msg = screen.posted_messages[0]
        assert msg.kwargs["param"] == "value-with-dashes"
        assert msg.kwargs["param2"] == "value_with_underscores"

    def test_push_modal_with_none_screen(self):
        """push_modal should accept None (edge case)."""
        screen = ConcreteScreenMessenger()
        screen.push_modal(None)

        msg = screen.posted_messages[0]
        assert msg.screen is None

    def test_mixin_inheritance_chain(self):
        """ScreenMessenger should work in inheritance chains."""
        class BaseScreen(ScreenMessenger):
            def __init__(self):
                self.messages = []

            def post_message(self, message):
                self.messages.append(message)

        class DerivedScreen(BaseScreen):
            def some_action(self):
                self.navigate_to("home")

        screen = DerivedScreen()
        screen.some_action()

        assert len(screen.messages) == 1
        assert isinstance(screen.messages[0], NavigateTo)
