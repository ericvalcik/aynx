"""Bottom status bar showing connection state and key hints."""

from __future__ import annotations

from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Static
from textual.app import ComposeResult
from textual.containers import Horizontal


class StatusBar(Widget):
    """Persistent bottom bar with connection status and keybind hints."""

    view_name: reactive[str] = reactive("Portfolio")
    connected: reactive[bool] = reactive(False)

    DEFAULT_CSS = """
    StatusBar {
        dock: bottom;
        height: 1;
        background: $primary;
        color: $text;

        #status-left {
            width: 1fr;
            padding: 0 1;
        }

        #status-center {
            width: auto;
            text-style: bold;
        }

        #status-right {
            width: auto;
            padding: 0 1;
            text-align: right;
        }

        Horizontal {
            height: 1;
        }
    }
    """

    def compose(self) -> ComposeResult:
        with Horizontal():
            yield Static("", id="status-left")
            yield Static("", id="status-center")
            yield Static("", id="status-right")

    def on_mount(self) -> None:
        self._update_bar()

    def watch_view_name(self, value: str) -> None:
        self._update_bar()

    def watch_connected(self, value: bool) -> None:
        self._update_bar()

    def _update_bar(self) -> None:
        left = self.query_one("#status-left", Static)
        center = self.query_one("#status-center", Static)
        right = self.query_one("#status-right", Static)

        conn = "[green]IB Connected[/]" if self.connected else "[yellow]Mock Data[/]"
        left.update(f" {conn}")
        center.update(f" {self.view_name} ")
        right.update(" j/k:Nav  Enter:Detail  1-5:View  ?:Help  q:Quit ")
