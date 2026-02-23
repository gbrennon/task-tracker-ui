from textual.app import App
from pathlib import Path

from task_tracker_tui.presentation.screens import (
    HomeScreen,
    CreateTaskScreen,
    TaskListScreen,
    TaskDetailScreen,
    ActiveTaskScreen,
    CompleteTaskScreen,
    TaskSummaryScreen
)
from task_tracker_tui.presentation.router import Router, ScreenName


class TaskTrackerApp(App):
    """Main Textual application."""

    CSS_PATH = [
        Path(__file__).parent / "css/app.tcss",
        Path(__file__).parent / "css/confirm_modal.tcss",
        Path(__file__).parent / "css/home_screen.tcss",
        Path(__file__).parent / "css/task_list_screen.tcss",
        Path(__file__).parent / "css/task_detail_screen.tcss",
        Path(__file__).parent / "css/create_task_screen.tcss",
        Path(__file__).parent / "css/active_task_screen.tcss",
        Path(__file__).parent / "css/complete_task_screen.tcss",
        Path(__file__).parent / "css/task_timer_widget.tcss",
        Path(__file__).parent / "css/task_action_bar.tcss",
    ]

    TITLE = "Task Tracker"

    _router: Router

    def __init__(
        self,
        create_task_service,
        get_task_service,
        get_all_tasks_service,
        toggle_task_timer_service,
        complete_task_service,
        update_task_notes_service,
    ):
        super().__init__()
        self.create_task_service = create_task_service
        self.get_task_service = get_task_service
        self.get_all_tasks_service = get_all_tasks_service
        self.toggle_task_timer_service = toggle_task_timer_service
        self.complete_task_service = complete_task_service
        self.update_task_notes_service = update_task_notes_service
        self.router = None

    def on_mount(self) -> None:
        """Initialize router and show home screen when app starts."""
        # Initialize router
        self.router = Router(self)

        # Register all screens
        self.router.register_screen(ScreenName.HOME, HomeScreen)
        self.router.register_screen(ScreenName.CREATE_TASK, CreateTaskScreen)
        self.router.register_screen(ScreenName.TASK_LIST, TaskListScreen)
        self.router.register_screen(ScreenName.TASK_DETAIL, TaskDetailScreen)
        self.router.register_screen(ScreenName.ACTIVE_TASK, ActiveTaskScreen)
        self.router.register_screen(ScreenName.COMPLETE_TASK, CompleteTaskScreen)
        self.router.register_screen(ScreenName.TASK_SUMMARY, TaskSummaryScreen)

        # Show home screen
        self.push_screen(HomeScreen())
