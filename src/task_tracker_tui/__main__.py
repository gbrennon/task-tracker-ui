#!/usr/bin/env python3
"""Main entry point for the Transcript Review Task Tracker."""

from task_tracker_tui.presentation import TaskTrackerApp
from task_tracker_tui.presentation.di import create_composition_root


def main():
    """Initialize and run the application."""
    # Dependency injection - following Dependency Inversion Principle
    # Using the composition root to get all dependencies
    container = create_composition_root()
    repository = container.resolve("task_repository")
    create_task_service = container.resolve("create_task_service")
    get_task_service = container.resolve("get_task_service")
    get_all_tasks_service = container.resolve("get_all_tasks_service")
    toggle_task_timer_service = container.resolve("toggle_task_timer_service")
    complete_task_service = container.resolve("complete_task_service")
    update_task_notes_service = container.resolve("update_task_notes_service")

    app = TaskTrackerApp(
        create_task_service=create_task_service,
        get_task_service=get_task_service,
        get_all_tasks_service=get_all_tasks_service,
        toggle_task_timer_service=toggle_task_timer_service,
        complete_task_service=complete_task_service,
        update_task_notes_service=update_task_notes_service,
    )

    app.run()


if __name__ == "__main__":
    main()
