import asyncio

from textual.binding import Binding
from textual.widgets import Header, Footer, Static
from textual.containers import Container

from task_tracker_tui.core.ports import NavigatorPort
from .app_screen import AppScreen
from ..components.common_confirm import CommonConfirm


class HomeScreen(AppScreen):
    """Home screen with instructions and menu."""

    BINDINGS = [
        Binding("n", "new_task", "New Task"),
        Binding("l", "list_tasks", "List Tasks"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, navigator: NavigatorPort, **kwargs):
        super().__init__(navigator=navigator, **kwargs)

    def compose(self):
        yield Header()
        yield Container(
            Static(
                "\U0001f3af [bold cyan]Welcome to the Task Tracker[/bold cyan]\n\n"
                "This tool helps you track time spent on transcript review tasks.\n\n"
                "[bold yellow]\U0001f4dd Instructions:[/bold yellow]\n"
                "  • Start a new task by providing Task ID and Stage UUID\n"
                "  • Timer automatically starts when you create a task\n"
                "  • Pause/Resume the timer as needed during your work\n"
                "  • Complete the task when done to see final statistics\n"
                "  • Navigate through old tasks to review history\n\n"
                "[bold yellow]\U0001f3ae Navigation:[/bold yellow]\n"
                "  • h/j/k/l - Navigate (vim-style)\n"
                "  • h/l     - Move left/right in menus\n"
                "  • j/k     - Move down/up in lists\n\n"
                "[bold green]\U0001f680 What would you like to do?[/bold green]\n"
                "  [n] Start a NEW task\n"
                "  [l] LIST all tasks\n"
                "  [q] QUIT\n",
                id="instructions"
            ),
            id="home-container"
        )
        yield Footer()

    def action_new_task(self):
        self.navigator.navigate_to("create_task")

    def action_list_tasks(self):
        self.navigator.navigate_to("task_list")

    def action_quit(self):
        async def do_quit():
            self.navigator.exit_application()

        async def on_confirm():
            await do_quit()

        confirm = CommonConfirm("Are you sure you want to quit?", on_confirm=on_confirm)
        self.navigator.push_modal(confirm)
