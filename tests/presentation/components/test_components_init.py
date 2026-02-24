"""Tests for presentation components - simple unit tests."""

import pytest
from unittest.mock import MagicMock

from task_tracker_tui.presentation.components.common_confirm import CommonConfirm
from task_tracker_tui.presentation.components.confirm_dialog import ConfirmDialog
from task_tracker_tui.presentation.components.task_action_bar import TaskActionBar
from task_tracker_tui.presentation.components.task_timer_widget import TaskTimerWidget


@pytest.mark.unit
class TestCommonConfirm:
    def test_common_confirm_init(self):
        dialog = CommonConfirm(message="Test")
        assert dialog.message == "Test"

    def test_common_confirm_init_with_callbacks(self):
        on_confirm = MagicMock()
        on_cancel = MagicMock()
        dialog = CommonConfirm(
            message="Test",
            on_confirm=on_confirm,
            on_cancel=on_cancel
        )
        assert dialog.on_confirm == on_confirm
        assert dialog.on_cancel == on_cancel

    def test_common_confirm_has_compose(self):
        dialog = CommonConfirm(message="Test")
        assert hasattr(dialog, 'compose')


@pytest.mark.unit
class TestConfirmDialog:
    def test_confirm_dialog_init(self):
        dialog = ConfirmDialog(message="Test")
        assert dialog.message == "Test"

    def test_confirm_dialog_init_with_callback(self):
        on_confirm = MagicMock()
        dialog = ConfirmDialog(message="Test", on_confirm=on_confirm)
        assert dialog.on_confirm == on_confirm

    def test_confirm_dialog_has_compose(self):
        dialog = ConfirmDialog(message="Test")
        assert hasattr(dialog, 'compose')


@pytest.mark.unit
class TestTaskActionBar:
    def test_task_action_bar_init(self):
        bar = TaskActionBar()
        assert bar.task_id is None
        assert bar.on_pause_resume is None

    def test_task_action_bar_init_with_callbacks(self):
        on_pause_resume = MagicMock()
        on_complete = MagicMock()
        on_back = MagicMock()
        bar = TaskActionBar(
            task_id="test-123",
            on_pause_resume=on_pause_resume,
            on_complete=on_complete,
            on_back=on_back
        )
        assert bar.task_id == "test-123"
        assert bar.on_pause_resume == on_pause_resume
        assert bar.on_complete == on_complete
        assert bar.on_back == on_back

    def test_task_action_bar_has_compose(self):
        bar = TaskActionBar()
        assert hasattr(bar, 'compose')


@pytest.mark.unit
class TestTaskTimerWidget:
    def test_task_timer_widget_init(self):
        widget = TaskTimerWidget()
        assert widget.task_id is None
        assert widget.current_task is None

    def test_task_timer_widget_init_with_task_id(self):
        mock_service = MagicMock()
        widget = TaskTimerWidget(task_id="test-123", get_task_service=mock_service)
        assert widget.task_id == "test-123"

    def test_task_timer_widget_has_compose(self):
        mock_service = MagicMock()
        widget = TaskTimerWidget(get_task_service=mock_service)
        assert hasattr(widget, 'compose')

    def test_task_timer_widget_has_updated_message(self):
        assert hasattr(TaskTimerWidget, 'Updated')
