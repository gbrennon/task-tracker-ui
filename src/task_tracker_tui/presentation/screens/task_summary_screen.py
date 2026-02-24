from textual.widgets import Footer, Header, Static

from task_tracker_tui.core.ports import NavigatorPort
from .app_screen import AppScreen


class TaskSummaryScreen(AppScreen):
    """Screen to display summary of a completed task."""

    def __init__(
        self,
        navigator: NavigatorPort,
        task_summary: str,
        **kwargs
    ):
        super().__init__(navigator=navigator, **kwargs)
        self.task_summary = task_summary

    def compose(self):
        yield Header()
        yield Static(
            f"\U0001f4c8 [bold cyan]Task Summary[/bold cyan]\n\n"
            f"{self.task_summary}\n\n"
            "\U0001f680 Press [b]q[/b] to return to the home screen.",
            id="task-summary-content"
        )
        yield Footer()
