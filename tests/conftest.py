import tempfile
import pytest
from pathlib import Path
from unittest.mock import Mock

from task_tracker_tui.presentation.components.common_confirm import CommonConfirm


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "unit: mark a test as a unit test.")
    config.addinivalue_line("markers", "integration: mark a test as an integration test.")
    config.addinivalue_line("markers", "e2e: mark a test as an end-to-end test.")


@pytest.fixture
def confirm_fixture() -> tuple[CommonConfirm, Mock, Mock, Mock]:
    on_confirm = Mock()
    on_cancel = Mock()
    dismiss_fn = Mock()
    confirm = CommonConfirm("Test", on_confirm=on_confirm, on_cancel=on_cancel, dismiss_fn=dismiss_fn)
    return confirm, on_confirm, on_cancel, dismiss_fn

@pytest.fixture
def temp_json_file() -> Path:
    """Fixture that provides a temporary JSON file path.
    
    Creates a temporary directory and yields a Path to a JSON file within it.
    The directory and file are automatically cleaned up after the test completes.
    Use this fixture to avoid repeating tempfile.TemporaryDirectory() in each test.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "test.json"
        yield file_path
