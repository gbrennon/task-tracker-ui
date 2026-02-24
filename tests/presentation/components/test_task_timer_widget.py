"""Tests for TaskTimerWidget component.

Tests verify that the timer widget:
1. Can be instantiated with task_id and service
2. Has necessary dependencies
3. Handles missing task_id gracefully
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from task_tracker_tui.presentation.components import TaskTimerWidget
from task_tracker_tui.core.models import Task, TaskTimer
from datetime import datetime


@pytest.fixture
def mock_task():
    """Create a mock task for testing."""
    return Task(
        title="Test Task",
        description="Test description",
        task_id="task-123",
        stage_uuid="stage-456",
        timer=TaskTimer(
            started_at=datetime.now(),
            paused_at=None,
        ),
        notes="Test notes",
        created_at=datetime.now(),
        completed_at=None,
    )


@pytest.fixture
def mock_get_task_service():
    """Create a mock GetTaskPort service."""
    service = AsyncMock()
    return service


class TestTaskTimerWidgetInitialization:
    """Test TaskTimerWidget initialization."""

    def test_create_widget_without_parameters(self):
        """TaskTimerWidget should be instantiable without parameters."""
        widget = TaskTimerWidget()
        assert widget.task_id is None
        assert widget.get_task_service is None
        assert widget.current_task is None

    def test_create_widget_with_task_id(self):
        """TaskTimerWidget should accept task_id parameter."""
        widget = TaskTimerWidget(task_id="task-123")
        assert widget.task_id == "task-123"

    def test_create_widget_with_service(self):
        """TaskTimerWidget should accept get_task_service parameter."""
        service = AsyncMock()
        widget = TaskTimerWidget(get_task_service=service)
        assert widget.get_task_service == service

    def test_create_widget_with_all_parameters(self):
        """TaskTimerWidget should accept both task_id and service."""
        service = AsyncMock()
        widget = TaskTimerWidget(task_id="task-123", get_task_service=service)
        assert widget.task_id == "task-123"
        assert widget.get_task_service == service


class TestTaskTimerWidgetCompose:
    """Test widget composition."""

    def test_compose_creates_timer_display(self):
        """compose should create static element with timer_display id."""
        widget = TaskTimerWidget()

        # Get the generator from compose
        result = list(widget.compose())

        # Should have created at least one element
        assert len(result) > 0

    def test_compose_result_type(self):
        """compose should return ComposeResult."""
        widget = TaskTimerWidget()
        result = widget.compose()

        # ComposeResult is a generator/iterator
        assert hasattr(result, "__iter__")


class TestTaskTimerWidgetMessages:
    """Test widget messages."""

    def test_updated_message_creation(self):
        """TaskTimerWidget.Updated message should be instantiable."""
        msg = TaskTimerWidget.Updated()
        assert isinstance(msg, TaskTimerWidget.Updated)

    def test_updated_message_is_message(self):
        """Updated should be a Textual Message."""
        from textual.message import Message

        msg = TaskTimerWidget.Updated()
        assert isinstance(msg, Message)


class TestTaskTimerWidgetEdgeCases:
    """Test edge cases and special scenarios."""

    def test_widget_has_updated_message_class(self):
        """TaskTimerWidget should have Updated message class."""
        assert hasattr(TaskTimerWidget, "Updated")
        assert issubclass(TaskTimerWidget.Updated, TaskTimerWidget.Updated.__bases__[0])

    def test_widget_inherits_from_static(self):
        """TaskTimerWidget should inherit from Static widget."""
        from textual.widgets import Static

        widget = TaskTimerWidget()
        assert isinstance(widget, Static)

    def test_default_values(self):
        """Widget should initialize with None defaults."""
        widget = TaskTimerWidget()
        assert widget.current_task is None
        assert widget.task_id is None
        assert widget.get_task_service is None


class TestTaskTimerWidgetUpdateDisplay:
    """Test update_display method."""

    @pytest.mark.asyncio
    async def test_update_display_returns_early_when_no_task_id(self):
        widget = TaskTimerWidget()
        # Should not raise, just return immediately
        await widget.update_display()
        assert widget.current_task is None

    @pytest.mark.asyncio
    async def test_update_display_returns_early_when_task_not_found(self):
        service = AsyncMock()
        service.execute.return_value = MagicMock(task=None)
        widget = TaskTimerWidget(task_id="t1", get_task_service=service)
        await widget.update_display()
        assert widget.current_task is None

    @pytest.mark.asyncio
    async def test_update_display_sets_current_task(self, mock_task, mock_get_task_service):
        mock_get_task_service.execute.return_value = MagicMock(task=mock_task)
        widget = TaskTimerWidget(task_id="task-123", get_task_service=mock_get_task_service)
        mock_static = MagicMock()
        widget.query_one = MagicMock(return_value=mock_static)
        widget.post_message = MagicMock()

        await widget.update_display()

        assert widget.current_task is mock_task
        mock_static.update.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_display_posts_updated_message(self, mock_task, mock_get_task_service):
        mock_get_task_service.execute.return_value = MagicMock(task=mock_task)
        widget = TaskTimerWidget(task_id="task-123", get_task_service=mock_get_task_service)
        widget.query_one = MagicMock(return_value=MagicMock())
        widget.post_message = MagicMock()

        await widget.update_display()

        widget.post_message.assert_called_once()
        assert isinstance(widget.post_message.call_args[0][0], TaskTimerWidget.Updated)

    @pytest.mark.asyncio
    async def test_update_display_includes_notes_when_present(self, mock_task, mock_get_task_service):
        mock_task.notes = "important note"
        mock_get_task_service.execute.return_value = MagicMock(task=mock_task)
        widget = TaskTimerWidget(task_id="task-123", get_task_service=mock_get_task_service)
        captured = {}
        mock_static = MagicMock()
        mock_static.update.side_effect = lambda text: captured.update({"text": text})
        widget.query_one = MagicMock(return_value=mock_static)
        widget.post_message = MagicMock()

        await widget.update_display()

        assert "important note" in captured["text"]

    @pytest.mark.asyncio
    async def test_update_display_no_notes_line_when_empty(self, mock_get_task_service):
        task = Task(task_id="t1", stage_uuid="s1", title="T", description="", notes="")
        mock_get_task_service.execute.return_value = MagicMock(task=task)
        widget = TaskTimerWidget(task_id="t1", get_task_service=mock_get_task_service)
        captured = {}
        mock_static = MagicMock()
        mock_static.update.side_effect = lambda text: captured.update({"text": text})
        widget.query_one = MagicMock(return_value=mock_static)
        widget.post_message = MagicMock()

        await widget.update_display()

        assert "Notes:" not in captured.get("text", "")


class TestTaskTimerWidgetOnMount:
    """Test on_mount method."""

    def test_on_mount_calls_update_display_and_set_interval(self):
        widget = TaskTimerWidget(task_id="t1")
        widget.update_display = MagicMock()
        widget.set_interval = MagicMock()

        widget.on_mount()

        widget.update_display.assert_called_once()
        widget.set_interval.assert_called_once_with(0.25, widget.update_display)
