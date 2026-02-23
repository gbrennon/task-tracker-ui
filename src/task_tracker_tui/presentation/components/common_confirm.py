from textual.screen import ModalScreen
from textual.widgets import Static, Button
from textual.containers import Container, Horizontal
from textual.app import ComposeResult
from textual import on
import asyncio


class CommonConfirm(ModalScreen):
    """A reusable modal confirmation dialog."""
    def __init__(self, message: str, on_confirm=None, on_cancel=None, yes_label="Yes", no_label="No", dismiss_fn=None):
        super().__init__()
        self.message = message
        self.on_confirm = on_confirm
        self.on_cancel = on_cancel
        self.yes_label = yes_label
        self.no_label = no_label
        self._dismiss_fn = dismiss_fn or self.dismiss

    def compose(self) -> ComposeResult:
        yield Container(
            Static(self.message, id="confirm-message"),
            Horizontal(
                Button(self.yes_label, variant="primary", id="confirm-yes"),
                Button(self.no_label, variant="default", id="confirm-no"),
                id="confirm-buttons"
            ),
            id="confirm-dialog"
        )

    @on(Button.Pressed, "#confirm-yes")
    async def handle_yes(self) -> None:
        if self.on_confirm:
            result = self.on_confirm()
            if asyncio.iscoroutine(result):
                await result
        self._dismiss_fn(True)

    @on(Button.Pressed, "#confirm-no")
    async def handle_no(self) -> None:
        if self.on_cancel:
            result = self.on_cancel()
            if asyncio.iscoroutine(result):
                await result
        self._dismiss_fn(False)
