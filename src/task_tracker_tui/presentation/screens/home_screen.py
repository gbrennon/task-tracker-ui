from textual.screen import Screen
from textual.binding import Binding
from textual.widgets import Button, Header, Footer, Static
from textual.containers import Container, Horizontal

from ..components.common_confirm import CommonConfirm
from ..router import ScreenName

class HomeScreen(Screen):
    """Home screen with instructions and menu."""

    BINDINGS = [
        Binding("n", "new_task", "New Task"),
        Binding("l", "list_tasks", "List Tasks"),
        Binding("q", "quit", "Quit"),
    ]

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
        self.app.router.push_screen(ScreenName.CREATE_TASK)

    def action_list_tasks(self):
        self.app.router.push_screen(ScreenName.TASK_LIST)

    def action_quit(self):
        def do_quit():
            self.app.exit()
        self.app.push_screen(
            CommonConfirm(
                "Are you sure you want to quit?",
                on_confirm=do_quit,
                on_cancel=None,
                yes_label="Yes",
                no_label="No"
            )
        )

