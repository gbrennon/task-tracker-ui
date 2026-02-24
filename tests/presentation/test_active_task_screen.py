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
