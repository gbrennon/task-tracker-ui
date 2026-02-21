run:
    uv run task-tracker-tui

test:
    uv run pytest --cov=src/task_tracker_tui --cov-report=term-missing:skip-covered

unit-test:
    uv run pytest tests/task_tracker_tui/models --cov=src/task_tracker_tui/models --cov-report=term-missing:skip-covered

integration-test:
    uv run pytest tests/task_tracker_tui/service --cov=src/task_tracker_tui/service --cov-report=term-missing:skip-covered

e2e-test:
    uv run pytest tests/task_tracker_tui/ui --cov=src/task_tracker_tui/ui --cov-report=term-missing:skip-covered
