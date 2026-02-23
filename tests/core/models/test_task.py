import pytest
from datetime import datetime, timedelta
from task_tracker_tui.core.models.task import Task

import pytest
from datetime import datetime
from task_tracker_tui.core.models.task import Task

@pytest.mark.unit
class TestTask:
    def test_init_when_minimal_then_defaults_set(self):
        t = Task(title='Test', description='Test', task_id='1', stage_uuid='abc')
        assert t.task_id == '1'
        assert t.stage_uuid == 'abc'
        assert isinstance(t.created_at, datetime)
        assert not t.is_completed()

    def test_complete_when_called_then_sets_completed(self):
        t = Task(title='Test', description='Test', task_id='2', stage_uuid='def')
        t.complete()
        assert t.is_completed()
        assert t.completed_at is not None

    def test_timer_methods_when_start_and_pause_then_state_changes(self):
        t = Task(title='Test', description='Test', task_id='3', stage_uuid='ghi')
        t.start_timer()
        assert t.timer.is_running
        t.pause_timer()
        assert not t.timer.is_running

    def test_to_dict_and_from_dict_when_serialized_then_restores_equivalent(self):
        t = Task(title='Test', description='Test', task_id='4', stage_uuid='jkl', notes='note')
        t.complete()
        d = t.to_dict()
        t2 = Task.from_dict(d)
        assert t2.task_id == t.task_id
        assert t2.stage_uuid == t.stage_uuid
        assert t2.notes == t.notes
        assert t2.completed_at == t.completed_at

    def test_is_completed_when_not_completed_then_false(self):
        t = Task(title='Test', description='Test', task_id='5', stage_uuid='mno')
        assert not t.is_completed()

    def test_is_completed_when_completed_then_true(self):
        t = Task(title='Test', description='Test', task_id='6', stage_uuid='pqr')
        t.complete()
        assert t.is_completed()

    def test_from_dict_when_running_and_started_at_then_restores_started_at(self):
        from datetime import datetime, timedelta
        now = datetime.now()
        d = {
            "task_id": "7",
            "stage_uuid": "stu",
            "created_at": now.isoformat(),
            "completed_at": None,
            "elapsed_minutes": 5.0,
            "is_running": True,
            "started_at": (now - timedelta(minutes=2)).isoformat(),
            "notes": "test"
        }
        t = Task.from_dict(d)
        assert t.timer.is_running
        assert t.timer.started_at is not None

