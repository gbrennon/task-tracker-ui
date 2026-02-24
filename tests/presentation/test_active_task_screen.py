"""Tests for ActiveTaskScreen auto-pause/resume lifecycle."""

import pytest
from unittest.mock import MagicMock, AsyncMock

from task_tracker_tui.presentation.screens.active_task_screen import ActiveTaskScreen
from task_tracker_tui.core.models import Task


def _make_screen(task_id="task-1"):
    return ActiveTaskScreen(
        navigator=MagicMock(),
        toggle_task_timer_service=MagicMock(),
        get_task_service=MagicMock(),
        update_task_notes_service=MagicMock(),
        task_id=task_id,
    )


def _mock_task(is_running: bool, is_completed: bool = False):
    task = MagicMock()
    task.is_completed.return_value = is_completed
    task.timer.is_running = is_running
    return task


@pytest.mark.unit
class TestActiveTaskScreenInit:
    def test_stores_task_id(self):
        screen = _make_screen(task_id="abc")
        assert screen.task_id == "abc"

    def test_compose_creates_widgets(self):
        screen = _make_screen()
        assert len(list(screen.compose())) > 0


@pytest.mark.unit
class TestActiveTaskScreenFetchTask:
    @pytest.mark.asyncio
    async def test_fetch_task_returns_none_when_no_task_id(self):
        screen = _make_screen()
        screen.task_id = None
        result = await screen._fetch_task()
        assert result is None

    @pytest.mark.asyncio
    async def test_fetch_task_calls_service_with_correct_id(self):
        task = _mock_task(is_running=False)
        screen = _make_screen(task_id="xyz")
        screen.get_task_service.execute = AsyncMock(
            return_value=MagicMock(task=task)
        )
        result = await screen._fetch_task()
        assert result is task
        screen.get_task_service.execute.assert_called_once()


@pytest.mark.unit
class TestActiveTaskScreenAutoResume:
    """_auto_resume must start the timer only when task is paused and not completed."""

    @pytest.mark.asyncio
    async def test_resumes_paused_task(self):
        task = _mock_task(is_running=False, is_completed=False)
        screen = _make_screen()
        screen._fetch_task = AsyncMock(return_value=task)
        screen.toggle_task_timer_service.execute = AsyncMock()

        await screen._auto_resume()

        screen.toggle_task_timer_service.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_does_not_resume_already_running_task(self):
        task = _mock_task(is_running=True, is_completed=False)
        screen = _make_screen()
        screen._fetch_task = AsyncMock(return_value=task)
        screen.toggle_task_timer_service.execute = AsyncMock()

        await screen._auto_resume()

        screen.toggle_task_timer_service.execute.assert_not_called()

    @pytest.mark.asyncio
    async def test_does_not_resume_completed_task(self):
        task = _mock_task(is_running=False, is_completed=True)
        screen = _make_screen()
        screen._fetch_task = AsyncMock(return_value=task)
        screen.toggle_task_timer_service.execute = AsyncMock()

        await screen._auto_resume()

        screen.toggle_task_timer_service.execute.assert_not_called()

    @pytest.mark.asyncio
    async def test_does_nothing_when_task_not_found(self):
        screen = _make_screen()
        screen._fetch_task = AsyncMock(return_value=None)
        screen.toggle_task_timer_service.execute = AsyncMock()

        await screen._auto_resume()

        screen.toggle_task_timer_service.execute.assert_not_called()


@pytest.mark.unit
class TestActiveTaskScreenAutoPause:
    """_auto_pause must stop the timer only when task is running and not completed."""

    @pytest.mark.asyncio
    async def test_pauses_running_task(self):
        task = _mock_task(is_running=True, is_completed=False)
        screen = _make_screen()
        screen._fetch_task = AsyncMock(return_value=task)
        screen.toggle_task_timer_service.execute = AsyncMock()

        await screen._auto_pause()

        screen.toggle_task_timer_service.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_does_not_pause_already_paused_task(self):
        task = _mock_task(is_running=False, is_completed=False)
        screen = _make_screen()
        screen._fetch_task = AsyncMock(return_value=task)
        screen.toggle_task_timer_service.execute = AsyncMock()

        await screen._auto_pause()

        screen.toggle_task_timer_service.execute.assert_not_called()

    @pytest.mark.asyncio
    async def test_does_not_pause_completed_task(self):
        task = _mock_task(is_running=True, is_completed=True)
        screen = _make_screen()
        screen._fetch_task = AsyncMock(return_value=task)
        screen.toggle_task_timer_service.execute = AsyncMock()

        await screen._auto_pause()

        screen.toggle_task_timer_service.execute.assert_not_called()

    @pytest.mark.asyncio
    async def test_does_nothing_when_task_not_found(self):
        screen = _make_screen()
        screen._fetch_task = AsyncMock(return_value=None)
        screen.toggle_task_timer_service.execute = AsyncMock()

        await screen._auto_pause()

        screen.toggle_task_timer_service.execute.assert_not_called()


@pytest.mark.unit
class TestActiveTaskScreenActions:
    """Tests for action methods and _on_* handlers."""

    def test_has_n_binding_for_edit_notes(self):
        keys = [b.key for b in ActiveTaskScreen.BINDINGS]
        assert "n" in keys

    def test_action_edit_notes_delegates_to_on_edit_notes(self):
        screen = _make_screen()
        screen._on_edit_notes = MagicMock()
        screen.action_edit_notes()
        screen._on_edit_notes.assert_called_once()

    def test_on_edit_notes_navigates_to_edit_notes(self):
        screen = _make_screen(task_id="task-99")
        screen._on_edit_notes()
        screen.navigator.navigate_to.assert_called_once_with(
            "edit_notes", task_id="task-99"
        )

    def test_on_complete_navigates_when_current_task_set(self):
        screen = _make_screen(task_id="task-99")
        screen.current_task = MagicMock()
        screen._on_complete()
        screen.navigator.navigate_to.assert_called_once_with(
            "complete_task", task_id="task-99"
        )

    def test_on_complete_does_nothing_when_current_task_not_set(self):
        screen = _make_screen()
        # current_task attribute is not set
        screen._on_complete()
        screen.navigator.navigate_to.assert_not_called()

    def test_on_back_pops_screen(self):
        screen = _make_screen()
        screen._on_back()
        screen.navigator.pop_current_screen.assert_called_once()

    def test_action_toggle_pause_delegates_to_on_pause_resume(self):
        screen = _make_screen()
        screen._on_pause_resume = MagicMock()
        screen.action_toggle_pause()
        screen._on_pause_resume.assert_called_once()

    def test_action_complete_delegates_to_on_complete(self):
        screen = _make_screen()
        screen._on_complete = MagicMock()
        screen.action_complete()
        screen._on_complete.assert_called_once()

    def test_action_back_to_menu_pops_screen(self):
        screen = _make_screen()
        screen.action_back_to_menu()
        screen.navigator.pop_current_screen.assert_called_once()

    def test_on_pause_resume_calls_run_worker(self):
        screen = _make_screen()
        screen.run_worker = MagicMock()
        screen._on_pause_resume()
        screen.run_worker.assert_called_once()
