from textual.app import App
from pathlib import Path

from task_tracker_tui.presentation.screens import (
    HomeScreen,
    CreateTaskScreen,
    TaskListScreen,
    TaskDetailScreen,
    ActiveTaskScreen,
    CompleteTaskScreen,
    TaskSummaryScreen,
    EditNotesScreen
)
from task_tracker_tui.presentation.router import Router, ScreenName
from task_tracker_tui.presentation.messages import NavigateTo, PopScreen, PushScreen, ExitApp
from task_tracker_tui.presentation.navigation import PresentationNavigator


class AppNavigator(PresentationNavigator):
    """Navigator that uses app's post_message (instead of screen's)."""
    
    def __init__(self, app):
        self.screen = app  # Use app instead of screen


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
        Path(__file__).parent / "css/edit_notes_screen.tcss",
        Path(__file__).parent / "css/task_timer_widget.tcss",
        Path(__file__).parent / "css/task_action_bar.tcss",
    ]

    TITLE = "Task Tracker"

    router: Router | None
    navigator: AppNavigator | None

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

        # Router and Navigator are initialized in on_mount
        self.router = None
        self.navigator = None

    def on_mount(self) -> None:
        """Initialize router and show home screen when app starts."""

        # Initialize navigator with app instance (app has post_message)
        self.navigator = AppNavigator(self)
        
        # Initialize router with navigator
        self.router = Router(self, self.navigator)

        # Register all screens
        self.router.register_screen(ScreenName.HOME, HomeScreen)
        self.router.register_screen(ScreenName.CREATE_TASK, CreateTaskScreen)
        self.router.register_screen(ScreenName.TASK_LIST, TaskListScreen)
        self.router.register_screen(ScreenName.TASK_DETAIL, TaskDetailScreen)
        self.router.register_screen(ScreenName.ACTIVE_TASK, ActiveTaskScreen)
        self.router.register_screen(ScreenName.COMPLETE_TASK, CompleteTaskScreen)
        self.router.register_screen(ScreenName.TASK_SUMMARY, TaskSummaryScreen)
        self.router.register_screen(ScreenName.EDIT_NOTES, EditNotesScreen)

        # Show home screen with proper navigator injection
        self.push_screen(HomeScreen(navigator=self.navigator, get_all_tasks_service=self.get_all_tasks_service))

    def on_navigate_to(self, message: NavigateTo) -> None:
        """Handle navigation requests from screens."""
        if self.router is not None:
            self.router.push_screen(message.screen_name, **message.kwargs)

    def on_pop_screen(self, message: PopScreen) -> None:
        """Handle pop screen requests from screens."""
        self.pop_screen()

    def on_push_screen(self, message: PushScreen) -> None:
        """Handle push screen requests from screens."""
        self.push_screen(message.screen)

    def on_exit_app(self, message: ExitApp) -> None:
        """Handle exit app requests from screens."""
        self.exit()
