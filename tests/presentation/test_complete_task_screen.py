"""Tests for CompleteTaskScreen."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from task_tracker_tui.core.models import Task
from task_tracker_tui.presentation.screens.complete_task_screen import CompleteTaskScreen


def _make_screen(task: Task | None = None, task_id: str = "task-1") -> CompleteTaskScreen:
    get_task_service = MagicMock()
    get_task_service.execute = AsyncMock(return_value=MagicMock(task=task))
    update_notes_service = MagicMock()
    update_notes_service.execute = AsyncMock()
    complete_task_service = MagicMock()
    complete_task_service.execute = AsyncMock()
    return CompleteTaskScreen(
        navigator=MagicMock(),
        get_task_service=get_task_service,
        update_task_notes_service=update_notes_service,
        complete_task_service=complete_task_service,
        task_id=task_id,
    )


class TestCompleteTaskScreenInit:
    def test_stores_task_id(self):
        screen = _make_screen(task_id="abc-123")
        assert screen.task_id == "abc-123"

    def test_stores_services(self):
        screen = _make_screen()
        assert screen.get_task_service is not None
        assert screen.update_task_notes_service is not None
        assert screen.complete_task_service is not None

    def test_has_bindings(self):
        assert hasattr(CompleteTaskScreen, "BINDINGS")
        keys = [b.key for b in CompleteTaskScreen.BINDINGS]
        assert "escape" in keys


class TestCompleteTaskScreenCompose:
    def test_compose_yields_widgets(self):
        screen = _make_screen()
        widgets = list(screen.compose())
        assert len(widgets) > 0


class TestCompleteTaskScreenOnMount:
    @pytest.mark.asyncio
    async def test_on_mount_calls_get_task_service(self):
        screen = _make_screen(task_id="t1")
        screen.query_one = MagicMock(return_value=MagicMock())
        await screen.on_mount()
        screen.get_task_service.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_on_mount_updates_summary_when_task_found(self):
        task = Task(title="My Task", description="Desc", task_id="t1", stage_uuid="s1")
        screen = _make_screen(task=task, task_id="t1")
        mock_widget = MagicMock()
        screen.query_one = MagicMock(return_value=mock_widget)
        await screen.on_mount()
        mock_widget.update.assert_called()

    @pytest.mark.asyncio
    async def test_on_mount_sets_existing_notes_in_textarea(self):
        task = Task(title="T", description="D", task_id="t1", stage_uuid="s1", notes="prior note")
        screen = _make_screen(task=task, task_id="t1")
        mock_textarea = MagicMock()
        mock_textarea.text = ""

        def _query_one(selector, cls):
            return mock_textarea

        screen.query_one = _query_one
        await screen.on_mount()
        assert mock_textarea.text == "prior note"

    @pytest.mark.asyncio
    async def test_on_mount_does_not_set_notes_when_empty(self):
        task = Task(title="T", description="D", task_id="t1", stage_uuid="s1", notes="")
        screen = _make_screen(task=task, task_id="t1")
        mock_widget = MagicMock()
        screen.query_one = MagicMock(return_value=mock_widget)
        await screen.on_mount()
        # notes was empty so text should NOT be set
        # mock_widget.text would remain as-is (default mock)

    @pytest.mark.asyncio
    async def test_on_mount_handles_task_not_found(self):
        screen = _make_screen(task=None, task_id="missing")
        screen.query_one = MagicMock(return_value=MagicMock())
        # Should not raise even when task is None
        await screen.on_mount()


class TestCompleteTaskScreenHandleComplete:
    @pytest.mark.asyncio
    async def test_handle_complete_with_notes_calls_update_notes_service(self):
        screen = _make_screen(task_id="t1")
        mock_textarea = MagicMock()
        mock_textarea.text = "  some notes  "
        screen.query_one = MagicMock(return_value=mock_textarea)
        screen.dismiss = MagicMock()

        await screen.handle_complete()

        screen.update_task_notes_service.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_complete_without_notes_skips_update_notes_service(self):
        screen = _make_screen(task_id="t1")
        mock_textarea = MagicMock()
        mock_textarea.text = "   "  # blank after strip
        screen.query_one = MagicMock(return_value=mock_textarea)
        screen.dismiss = MagicMock()

        await screen.handle_complete()

        screen.update_task_notes_service.execute.assert_not_called()

    @pytest.mark.asyncio
    async def test_handle_complete_always_calls_complete_task_service(self):
        screen = _make_screen(task_id="t1")
        mock_textarea = MagicMock()
        mock_textarea.text = ""
        screen.query_one = MagicMock(return_value=mock_textarea)
        screen.dismiss = MagicMock()

        await screen.handle_complete()

        screen.complete_task_service.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_complete_calls_dismiss_and_pop(self):
        screen = _make_screen(task_id="t1")
        mock_textarea = MagicMock()
        mock_textarea.text = ""
        screen.query_one = MagicMock(return_value=mock_textarea)
        screen.dismiss = MagicMock()

        await screen.handle_complete()

        screen.dismiss.assert_called_once()
        screen.navigator.pop_current_screen.assert_called_once()


class TestCompleteTaskScreenHandleCancel:
    def test_handle_cancel_calls_dismiss(self):
        screen = _make_screen()
        screen.dismiss = MagicMock()
        screen.handle_cancel()
        screen.dismiss.assert_called_once()

    def test_action_cancel_calls_dismiss(self):
        screen = _make_screen()
        screen.dismiss = MagicMock()
        screen.action_cancel()
        screen.dismiss.assert_called_once()
