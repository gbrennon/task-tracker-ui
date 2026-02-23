import pytest
from unittest.mock import Mock

from task_tracker_tui.presentation.components.common_confirm import CommonConfirm


def pytest_configure(config):
    config.addinivalue_line("markers", "unit: mark a test as a unit test.")
    config.addinivalue_line("markers", "integration: mark a test as an integration test.")
    config.addinivalue_line("markers", "e2e: mark a test as an end-to-end test.")


@pytest.fixture
def confirm_fixture():
    on_confirm = Mock()
    on_cancel = Mock()
    dismiss_fn = Mock()
    confirm = CommonConfirm("Test", on_confirm=on_confirm, on_cancel=on_cancel, dismiss_fn=dismiss_fn)
    return confirm, on_confirm, on_cancel, dismiss_fn
