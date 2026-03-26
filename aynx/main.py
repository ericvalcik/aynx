"""aynx — keyboard-driven terminal portfolio tracker."""

from __future__ import annotations

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import DataTable, Static, ListView, ListItem, Label
from textual.widget import Widget
from textual.screen import ModalScreen

from aynx.services.mock_client import MockClient
from aynx.views.portfolio import PortfolioView
from aynx.views.watchlist import WatchlistView
from aynx.widgets.detail_pane import DetailPane
from aynx.widgets.status_bar import StatusBar


# ── Help screen ──────────────────────────────────────────────────────────────

HELP_TEXT = """\
[bold]aynx — Keyboard Shortcuts[/bold]

 [bold]Navigation[/bold]
   j / k          Move cursor down / up
   g              Jump to first row
   G              Jump to last row
   Enter          Toggle detail pane for selected row
   Esc            Close detail pane

 [bold]Views[/bold]
   1              Portfolio (positions)
   2              Watchlist
   3              Orders        [dim](coming soon)[/dim]
   4              Trades        [dim](coming soon)[/dim]
   5              Account       [dim](coming soon)[/dim]

 [bold]General[/bold]
   :              Command palette
   ?              This help screen
   q              Quit

 [dim]Press Esc or ? to close this screen.[/dim]
"""


class HelpScreen(ModalScreen[None]):
    """Full-screen help overlay."""

    DEFAULT_CSS = """
    HelpScreen {
        align: center middle;

        #help-box {
            width: 60;
            height: auto;
            max-height: 80%;
            background: $surface;
            border: round $primary;
            padding: 1 2;
        }
    }
    """

    BINDINGS = [
        Binding("escape", "dismiss", "Close", show=False),
        Binding("question_mark", "dismiss", "Close", show=False),
    ]

    def compose(self) -> ComposeResult:
        yield Static(HELP_TEXT, id="help-box")


# ── Placeholder view for unbuilt tabs ────────────────────────────────────────

class PlaceholderView(Widget):
    """Stub view for tabs not yet implemented."""

    DEFAULT_CSS = """
    PlaceholderView {
        height: 1fr;
        content-align: center middle;
    }
    """

    def __init__(self, name: str) -> None:
        super().__init__()
        self.view_label = name

    def compose(self) -> ComposeResult:
        yield Static(
            f"[dim]{self.view_label} — coming soon[/dim]",
            classes="placeholder-text",
        )


# ── Sidebar ──────────────────────────────────────────────────────────────────

NAV_ITEMS = [
    ("1", "Portfolio"),
    ("2", "Watchlist"),
    ("3", "Orders"),
    ("4", "Trades"),
    ("5", "Account"),
]


class Sidebar(Widget):
    """Left navigation sidebar."""

    DEFAULT_CSS = """
    Sidebar {
        width: 20;
        dock: left;
        background: $surface;
        border-right: solid $primary-background;
        padding: 1 0;

        #sidebar-title {
            text-align: center;
            text-style: bold;
            color: $primary;
            padding: 0 1 1 1;
        }

        .nav-item {
            padding: 0 1;
            height: 1;
        }

        .nav-item.active {
            background: $primary;
            color: $text;
            text-style: bold;
        }

        .nav-item:hover {
            background: $primary 30%;
        }
    }
    """

    def compose(self) -> ComposeResult:
        yield Static("[bold]aynx[/bold]", id="sidebar-title")
        for key, label in NAV_ITEMS:
            item = Static(f" {key}  {label}", classes="nav-item", id=f"nav-{key}")
            yield item

    def set_active(self, key: str) -> None:
        for k, _ in NAV_ITEMS:
            widget = self.query_one(f"#nav-{k}", Static)
            if k == key:
                widget.add_class("active")
            else:
                widget.remove_class("active")


# ── Main App ─────────────────────────────────────────────────────────────────

class AynxApp(App):
    """Terminal portfolio tracker."""

    TITLE = "aynx"

    CSS = """
    Screen {
        layout: horizontal;
    }

    #main-content {
        width: 1fr;
    }

    .placeholder-text {
        width: 1fr;
        height: 1fr;
        content-align: center middle;
        text-style: italic;
        color: $text-muted;
    }
    """

    BINDINGS = [
        # Vim navigation — these need priority so they fire even when DataTable is focused
        Binding("j", "cursor_down", "Down", show=False, priority=True),
        Binding("k", "cursor_up", "Up", show=False, priority=True),
        Binding("g", "cursor_top", "Top", show=False, priority=True),
        Binding("shift+g", "cursor_bottom", "Bottom", show=False, priority=True),
        # Detail pane
        Binding("enter", "toggle_detail", "Detail", show=False, priority=True),
        Binding("escape", "close_detail", "Close", show=False, priority=True),
        # View switching
        Binding("1", "switch_view('1')", "Portfolio", show=False),
        Binding("2", "switch_view('2')", "Watchlist", show=False),
        Binding("3", "switch_view('3')", "Orders", show=False),
        Binding("4", "switch_view('4')", "Trades", show=False),
        Binding("5", "switch_view('5')", "Account", show=False),
        # General
        Binding("colon", "command_palette", show=False),
        Binding("question_mark", "help", "Help", show=False),
        Binding("q", "quit", "Quit", show=False),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.client = MockClient()
        self.current_view_key = "1"
        self.views: dict[str, Widget] = {}

    def compose(self) -> ComposeResult:
        yield Sidebar()
        with Vertical(id="main-content"):
            yield PortfolioView(self.client)
        yield DetailPane()
        yield StatusBar()

    def on_mount(self) -> None:
        sidebar = self.query_one(Sidebar)
        sidebar.set_active("1")
        # Focus the table so vim keys work immediately
        try:
            table = self.query_one("#portfolio-table", DataTable)
            table.focus()
        except Exception:
            pass

    # ── View switching ────────────────────────────────────────────────────

    def action_switch_view(self, key: str) -> None:
        if key == self.current_view_key:
            return
        self.current_view_key = key
        container = self.query_one("#main-content", Vertical)

        # Close detail pane on view switch
        self.query_one(DetailPane).collapse()

        # Remove old view
        for child in list(container.children):
            child.remove()

        # Mount new view
        view_map = {
            "1": lambda: PortfolioView(self.client),
            "2": lambda: WatchlistView(self.client),
            "3": lambda: PlaceholderView("Orders"),
            "4": lambda: PlaceholderView("Trades"),
            "5": lambda: PlaceholderView("Account"),
        }
        view_names = {"1": "Portfolio", "2": "Watchlist", "3": "Orders", "4": "Trades", "5": "Account"}

        new_view = view_map[key]()
        container.mount(new_view)

        # Update sidebar + status bar
        self.query_one(Sidebar).set_active(key)
        self.query_one(StatusBar).view_name = view_names[key]

        # Focus the table in new view
        self.set_timer(0.1, self._focus_active_table)

    def _focus_active_table(self) -> None:
        try:
            tables = self.query(DataTable)
            for t in tables:
                t.focus()
                break
        except Exception:
            pass

    # ── Vim-style navigation ──────────────────────────────────────────────

    def _get_active_table(self) -> DataTable | None:
        try:
            tables = self.query(DataTable)
            for t in tables:
                return t
        except Exception:
            pass
        return None

    def action_cursor_down(self) -> None:
        table = self._get_active_table()
        if table:
            table.action_cursor_down()

    def action_cursor_up(self) -> None:
        table = self._get_active_table()
        if table:
            table.action_cursor_up()

    def action_cursor_top(self) -> None:
        table = self._get_active_table()
        if table:
            table.action_scroll_top()

    def action_cursor_bottom(self) -> None:
        table = self._get_active_table()
        if table:
            table.action_scroll_bottom()

    # ── Detail pane ───────────────────────────────────────────────────────

    def action_toggle_detail(self) -> None:
        detail = self.query_one(DetailPane)
        if detail.expanded:
            detail.collapse()
            return

        # Get data from active view
        container = self.query_one("#main-content", Vertical)
        for child in container.children:
            if isinstance(child, PortfolioView):
                data = child.get_selected_row_data()
                if data:
                    detail.show_position(data)
                return
            elif isinstance(child, WatchlistView):
                data = child.get_selected_row_data()
                if data:
                    detail.show_quote(data)
                return

    def action_close_detail(self) -> None:
        self.query_one(DetailPane).collapse()

    # ── Help ──────────────────────────────────────────────────────────────

    def action_help(self) -> None:
        self.push_screen(HelpScreen())


def main() -> None:
    app = AynxApp()
    app.run()


if __name__ == "__main__":
    main()
