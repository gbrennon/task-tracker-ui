"""Tests for EditNotesScreen."""

import pytest
from unittest.mock import MagicMock, AsyncMock

from task_tracker_tui.presentation.screens.edit_notes_screen import EditNotesScreen


def _make_screen(task_id="task-1"):
    return EditNotesScreen(
        navigator=MagicMock(),
        get_task_service=MagicMock(),
        update_task_notes_service=MagicMock(),
        task_id=task_id,
    )


@pytest.mark.unit
class TestEditNotesScreenInit:
    def test_stores_task_id(self):
        screen = _make_screen(task_id="abc")
        assert screen.task_id == "abc"

    def test_defaults_task_id_to_none(self):
        screen = EditNotesScreen(
            navigator=MagicMock(),
            get_task_service=MagicMock(),
            update_task_notes_service=MagicMock(),
        )
        assert screen.task_id is None

    def test_stores_services(self):
        svc = MagicMock()
        update_svc = MagicMock()
        screen = EditNotesScreen(
            navigator=MagicMock(),
            get_task_service=svc,
            update_task_notes_service=update_svc,
            task_id="x",
        )
        assert screen.get_task_service is svc
        assert screen.update_task_notes_service is update_svc

    def test_has_n_binding_and_cancel_bindings(self):
        keys = [b.key for b in EditNotesScreen.BINDINGS]
        assert "escape" in keys
        assert "b" in keys

    def test_compose_creates_widgets(self):
        screen = _make_screen()
        assert len(list(screen.compose())) > 0


@pytest.mark.unit
class TestEditNotesScreenHandleSave:
    @pytest.mark.asyncio
    async def test_save_calls_update_service_with_notes(self):
        import textual._context as textual_context
        mock_app = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            screen = _make_screen()
            screen.update_task_notes_service.execute = AsyncMock(
                return_value=MagicMock(success=True)
            )
            notes_area = MagicMock()
            notes_area.text = "  my notes  "
            screen.query_one = MagicMock(return_value=notes_area)
            screen.dismiss = MagicMock()

            await screen.handle_save()

            screen.update_task_notes_service.execute.assert_called_once()
            call_args = screen.update_task_notes_service.execute.call_args[0][0]
            assert call_args.notes == "my notes"
            assert call_args.task_id == "task-1"
            screen.dismiss.assert_called_once()
        finally:
            textual_context.active_app.reset(token)

    @pytest.mark.asyncio
    async def test_save_strips_whitespace_from_notes(self):
        import textual._context as textual_context
        mock_app = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            screen = _make_screen()
            screen.update_task_notes_service.execute = AsyncMock(
                return_value=MagicMock(success=True)
            )
            notes_area = MagicMock()
            notes_area.text = "   "
            screen.query_one = MagicMock(return_value=notes_area)
            screen.dismiss = MagicMock()

            await screen.handle_save()

            call_args = screen.update_task_notes_service.execute.call_args[0][0]
            assert call_args.notes == ""
        finally:
            textual_context.active_app.reset(token)


@pytest.mark.unit
class TestEditNotesScreenHandleCancel:
    def test_cancel_calls_dismiss(self):
        import textual._context as textual_context
        mock_app = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            screen = _make_screen()
            screen.dismiss = MagicMock()

            screen.handle_cancel()

            screen.dismiss.assert_called_once()
        finally:
            textual_context.active_app.reset(token)

    def test_action_cancel_calls_dismiss(self):
        import textual._context as textual_context
        mock_app = MagicMock()
        token = textual_context.active_app.set(mock_app)
        try:
            screen = _make_screen()
            screen.dismiss = MagicMock()

            screen.action_cancel()

            screen.dismiss.assert_called_once()
        finally:
            textual_context.active_app.reset(token)
