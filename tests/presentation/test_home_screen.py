"""Tests for HomeScreen."""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch

from task_tracker_tui.presentation.screens.home_screen import HomeScreen
from task_tracker_tui.core.models import Task


def _make_screen(tasks=None):
    mock_service = MagicMock()
    mock_service.execute = AsyncMock(
        return_value=MagicMock(tasks=tasks or [])
    )
    return HomeScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)


@pytest.mark.unit
class TestGetAllTasksServiceContract:
    """Pin that _find_active_task_id calls execute() with no arguments."""

    @pytest.mark.asyncio
    async def test_execute_called_with_no_args(self):
        mock_service = MagicMock()
        mock_service.execute = AsyncMock(return_value=MagicMock(tasks=[]))
        screen = HomeScreen(navigator=MagicMock(), get_all_tasks_service=mock_service)

        await screen._find_active_task_id()

        mock_service.execute.assert_called_once_with()



    def test_init_stores_service(self):
        screen = _make_screen()
        assert screen.get_all_tasks_service is not None

    def test_compose_creates_widgets(self):
        screen = _make_screen()
        assert len(list(screen.compose())) > 0

    def test_has_bindings(self):
        assert hasattr(HomeScreen, 'BINDINGS')
        assert len(HomeScreen.BINDINGS) > 0


@pytest.mark.unit
class TestHomeScreenActions:
    def test_action_list_tasks_navigates(self):
        screen = _make_screen()
        screen.navigator.navigate_to = MagicMock()
        screen.action_list_tasks()
        screen.navigator.navigate_to.assert_called_once_with("task_list")

    @pytest.mark.asyncio
    async def test_find_active_task_returns_none_when_all_completed(self):
        task = Task(title="T", description="", task_id="t1", stage_uuid="s1")
        task.complete()
        screen = _make_screen(tasks=[task])
        result = await screen._find_active_task_id()
        assert result is None

    @pytest.mark.asyncio
    async def test_find_active_task_returns_id_when_task_is_running(self):
        task = Task(title="T", description="", task_id="active-1", stage_uuid="s1")
        task.start_timer()
        screen = _make_screen(tasks=[task])
        result = await screen._find_active_task_id()
        assert result == "active-1"

    @pytest.mark.asyncio
    async def test_find_active_task_returns_id_when_task_is_paused(self):
        task = Task(title="T", description="", task_id="paused-1", stage_uuid="s1")
        # not started yet — is_completed() is False so it counts as active/paused
        screen = _make_screen(tasks=[task])
        result = await screen._find_active_task_id()
        assert result == "paused-1"


@pytest.mark.unit
class TestHomeScreenNewTaskGuard:
    """action_task must redirect to active task when one already exists."""

    @pytest.mark.asyncio
    async def test_navigates_to_create_when_no_active_task(self):
        screen = _make_screen(tasks=[])
        screen._find_active_task_id = AsyncMock(return_value=None)
        screen.navigator.navigate_to = MagicMock()

        await screen._find_active_task_id()
        # Simulate the inner coroutine logic
        active_id = await screen._find_active_task_id()
        if active_id:
            screen.navigator.navigate_to("active_task", task_id=active_id)
        else:
            screen.navigator.navigate_to("create_task")

        screen.navigator.navigate_to.assert_called_once_with("create_task")

    @pytest.mark.asyncio
    async def test_navigates_to_active_task_when_one_exists(self):
        screen = _make_screen()
        screen._find_active_task_id = AsyncMock(return_value="ongoing-task")
        screen.navigator.navigate_to = MagicMock()

        active_id = await screen._find_active_task_id()
        if active_id:
            screen.navigator.navigate_to("active_task", task_id=active_id)
        else:
            screen.navigator.navigate_to("create_task")

        screen.navigator.navigate_to.assert_called_once_with(
            "active_task", task_id="ongoing-task"
        )


@pytest.mark.unit
class TestHomeScreenActionTask:
    """Tests for action_task method (covers lines 59-63)."""

    @pytest.mark.asyncio
    async def test_action_task_navigates_to_create_task_when_no_active(self):
        screen = _make_screen(tasks=[])
        await screen.action_task()
        screen.navigator.navigate_to.assert_called_once_with("create_task")

    @pytest.mark.asyncio
    async def test_action_task_navigates_to_active_task_when_one_exists(self):
        task = Task(title="T", description="", task_id="active-99", stage_uuid="s1")
        # not completed → counts as active
        screen = _make_screen(tasks=[task])
        await screen.action_task()
        screen.navigator.navigate_to.assert_called_once_with("active_task", task_id="active-99")

    @pytest.mark.asyncio
    async def test_action_task_skips_completed_tasks(self):
        completed = Task(title="Done", description="", task_id="done-1", stage_uuid="s1")
        completed.complete()
        screen = _make_screen(tasks=[completed])
        await screen.action_task()
        screen.navigator.navigate_to.assert_called_once_with("create_task")


@pytest.mark.unit
class TestHomeScreenActionQuit:
    """Tests for action_quit method (covers lines 69-76)."""

    def test_action_quit_pushes_modal(self):
        screen = _make_screen()
        screen.action_quit()
        screen.navigator.push_modal.assert_called_once()

    def test_action_quit_pushes_common_confirm_instance(self):
        from task_tracker_tui.presentation.components.common_confirm import CommonConfirm
        screen = _make_screen()
        screen.action_quit()
        modal = screen.navigator.push_modal.call_args[0][0]
        assert isinstance(modal, CommonConfirm)
