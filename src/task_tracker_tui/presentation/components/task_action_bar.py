from textual.widgets import Button
from textual.containers import Horizontal
from textual import on
from textual.app import ComposeResult


class TaskActionBar(Horizontal):
    """Widget containing action buttons for task management."""

    def __init__(self, task_id: str = None, on_pause_resume=None, on_complete=None, on_back=None, **kwargs):
        super().__init__(**kwargs)
        self.task_id = task_id
        self.on_pause_resume = on_pause_resume
        self.on_complete = on_complete
        self.on_back = on_back

    def compose(self) -> ComposeResult:
        yield Horizontal(
            Button("Pause/Resume", variant="default", id="pause_btn"),
            Button("Complete", variant="primary", id="complete_btn"),
            Button("Back to Menu", variant="default", id="back_btn"),
            id="action_buttons"
        )

    def update_button_state(self, is_running: bool):
        """Update the pause/resume button label based on timer state."""
        pause_btn = self.query_one("#pause_btn", Button)
        if is_running:
            pause_btn.label = "Pause"
        else:
            pause_btn.label = "Resume"

    @on(Button.Pressed, "#pause_btn")
    def handle_pause(self):
        if self.on_pause_resume:
            self.on_pause_resume()

    @on(Button.Pressed, "#complete_btn")
    def handle_complete(self):
        if self.on_complete:
            self.on_complete()

    @on(Button.Pressed, "#back_btn")
    def handle_back(self):
        if self.on_back:
            self.on_back()
