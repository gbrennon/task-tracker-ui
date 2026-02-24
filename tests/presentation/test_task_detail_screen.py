"""Tests for TaskDetailScreen."""

import pytest
from unittest.mock import MagicMock, Mock, AsyncMock, patch
import textual._context as textual_context

from task_tracker_tui.presentation.screens.task_detail_screen import TaskDetailScreen


def _make_screen(task_id=None):
    return TaskDetailScreen(
        navigator=MagicMock(),
        get_task_service=MagicMock(),
        task_id=task_id,
    )


@pytest.mark.unit
class TestTaskDetailScreenInit:
    """Test TaskDetailScreen initialization."""

    def test_init_stores_task_id(self):
        screen = _make_screen(task_id="test-task-id")
        assert screen.task_id == "test-task-id"

    def test_init_defaults_task_id_to_none(self):
        screen = _make_screen()
        assert screen.task_id is None

    def test_has_bindings(self):
        assert hasattr(TaskDetailScreen, 'BINDINGS')
        assert len(TaskDetailScreen.BINDINGS) > 0

    def test_compose_creates_widgets(self):
        screen = _make_screen(task_id="test-task-id")
        widgets = list(screen.compose())
        assert len(widgets) > 0

    def test_no_toggle_timer_service(self):
        """TaskDetailScreen is read-only and must not hold a timer service."""
        screen = _make_screen()
        assert not hasattr(screen, 'toggle_task_timer_service')


@pytest.mark.unit
class TestTaskDetailScreenActions:
    """Test TaskDetailScreen action methods."""

    def test_action_back_exists_and_callable(self):
        screen = _make_screen()
        assert callable(screen.action_back)

    def test_action_scroll_down_exists(self):
        screen = _make_screen()
        assert callable(getattr(screen, 'action_scroll_down'))

    def test_action_scroll_up_exists(self):
        screen = _make_screen()
        assert callable(getattr(screen, 'action_scroll_up'))

    def test_no_toggle_pause_action(self):
        """Read-only screen must not expose pause/resume action."""
        screen = _make_screen()
        assert not hasattr(screen, 'action_toggle_pause')

    def test_no_complete_action(self):
        """Read-only screen must not expose complete action."""
        screen = _make_screen()
        assert not hasattr(screen, 'action_complete')


@pytest.mark.unit
class TestTaskDetailScreenLoadTask:
    """Test TaskDetailScreen._load_task data display."""

    def _make_completed_task(self):
        from datetime import datetime
        task = MagicMock()
        task.is_completed.return_value = True
        task.task_id = "tid"
        task.stage_uuid = "suid"
        task.created_at.strftime.return_value = "2024-01-01 10:00:00"
        task.timer.is_running = False
        task.timer.format_elapsed.return_value = "10"
        task.completed_at.strftime.return_value = "2024-01-01 10:10:00"
        task.notes = "some notes"
        return task

    @pytest.mark.asyncio
    async def test_load_task_not_found_does_not_raise(self):
        mock_app = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            mock_service = MagicMock()
            mock_service.execute = AsyncMock(return_value=MagicMock(task=None))
            screen = TaskDetailScreen(navigator=MagicMock(), get_task_service=mock_service, task_id="x")
            screen.query_one = Mock()
            await screen._load_task()
            screen.query_one.assert_not_called()
        finally:
            textual_context.active_app.reset(token)

    @pytest.mark.asyncio
    async def test_load_task_populates_fields_for_completed_task(self):
        mock_app = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            task = self._make_completed_task()
            mock_service = MagicMock()
            mock_service.execute = AsyncMock(return_value=MagicMock(task=task))
            screen = TaskDetailScreen(navigator=MagicMock(), get_task_service=mock_service, task_id="tid")
            screen.query_one = Mock()
            await screen._load_task()
            assert screen.query_one.call_count > 0
        finally:
            textual_context.active_app.reset(token)

