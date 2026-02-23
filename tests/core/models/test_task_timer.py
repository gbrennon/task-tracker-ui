import pytest
from datetime import timedelta
from task_tracker_tui.core.models.task_timer import TaskTimer

@pytest.mark.unit
class TestTaskTimer:
    def test_start_and_pause_when_called_then_state_changes(self) -> None:
        timer = TaskTimer()
        timer.start()
        assert timer.is_running
        assert timer.started_at is not None
        timer.pause()
        assert not timer.is_running
        assert timer.started_at is None

    def test_get_current_elapsed_and_format_when_elapsed_then_correct(self) -> None:
        timer = TaskTimer()
        timer.elapsed_minutes = 10.0
        assert timer.get_current_elapsed() == 10.0
        assert timer.format_elapsed().startswith('10.')

    def test_accumulates_time_when_multiple_starts_then_sums(self) -> None:
        timer = TaskTimer()
        timer.start()
        timer.started_at -= timedelta(minutes=5)
        timer.pause()
        assert 4.9 < timer.elapsed_minutes < 5.1
        timer.start()
        timer.started_at -= timedelta(minutes=2)
        timer.pause()
        assert 6.9 < timer.elapsed_minutes < 7.1

    def test_pause_when_not_running_then_no_change(self) -> None:
        timer = TaskTimer()
        timer.pause()  # Should not raise or change state
        assert not timer.is_running
        assert timer.elapsed_minutes == 0.0

    def test_get_current_elapsed_when_running_then_includes_active(self) -> None:
        timer = TaskTimer()
        timer.start()
        timer.started_at -= timedelta(minutes=1)
        elapsed = timer.get_current_elapsed()
        assert 0.9 < elapsed < 1.1

