from textual.screen import Screen
from textual.widgets import Label, Button
from textual.containers import Container
from textual import on

from ..mixins import ScreenMessenger

class ConfirmationScreen(ScreenMessenger, Screen):
    def __init__(self, message: str, on_confirm, on_cancel=None):
        super().__init__()
        self.message = message
        self.on_confirm = on_confirm
        self.on_cancel = on_cancel

    def compose(self):
        yield Container(
            Label(self.message),
            Button("Confirm", id="confirm_btn"),
            Button("Cancel", id="cancel_btn")
        )

    @on(Button.Pressed, "#confirm_btn")
    def confirm(self):
        if self.on_confirm:
            self.on_confirm()
        self.pop_current_screen()

    @on(Button.Pressed, "#cancel_btn")
    def cancel(self):
        if self.on_cancel:
            self.on_cancel()
        self.pop_current_screen()
