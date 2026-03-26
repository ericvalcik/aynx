"""Expandable bottom detail pane for position / quote details."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Static


class DetailPane(Widget):
    """A collapsible bottom pane that shows details for the selected row."""

    symbol: reactive[str] = reactive("", layout=True)
    expanded: reactive[bool] = reactive(False, layout=True)

    DEFAULT_CSS = """
    DetailPane {
        dock: bottom;
        height: 0;
        background: $surface;
        border-top: solid $primary;
        padding: 0 1;
        overflow-y: auto;

        &.expanded {
            height: 14;
        }

        #detail-title {
            text-style: bold;
            color: $text;
            margin-bottom: 1;
        }

        #detail-body {
            color: $text-muted;
        }
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical():
            yield Static("", id="detail-title")
            yield Static("", id="detail-body")

    def watch_expanded(self, value: bool) -> None:
        if value:
            self.add_class("expanded")
        else:
            self.remove_class("expanded")

    def show_position(self, data: dict) -> None:
        self.symbol = data.get("symbol", "")
        self.expanded = True

        title = self.query_one("#detail-title", Static)
        body = self.query_one("#detail-body", Static)

        title.update(f"  {data.get('symbol', '')}  —  Position Detail")

        lines = []
        lines.append(f"  Qty: {data.get('qty', '')}    Avg Cost: {data.get('avg_cost', '')}    Last: {data.get('last', '')}")
        lines.append(f"  Mkt Value: {data.get('mkt_value', '')}    Unrealized P&L: {data.get('pnl', '')}  ({data.get('pnl_pct', '')})")
        lines.append("")
        lines.append(f"  Day Change: {data.get('day_chg', '')}  ({data.get('day_chg_pct', '')})")
        lines.append(f"  Currency: {data.get('currency', 'USD')}")
        lines.append("")
        lines.append("  [dim]Press Enter or Esc to close  |  Press d for full detail view[/dim]")

        body.update("\n".join(lines))

    def show_quote(self, data: dict) -> None:
        self.symbol = data.get("symbol", "")
        self.expanded = True

        title = self.query_one("#detail-title", Static)
        body = self.query_one("#detail-body", Static)

        title.update(f"  {data.get('symbol', '')}  —  Quote Detail")

        lines = []
        lines.append(f"  Last: {data.get('last', '')}    Bid: {data.get('bid', '')}    Ask: {data.get('ask', '')}")
        lines.append(f"  Open: {data.get('open', '')}    High: {data.get('high', '')}    Low: {data.get('low', '')}")
        lines.append(f"  Close: {data.get('close', '')}    Volume: {data.get('volume', '')}")
        lines.append(f"  Change: {data.get('change', '')}  ({data.get('change_pct', '')})")
        lines.append("")
        lines.append("  [dim]Press Enter or Esc to close[/dim]")

        body.update("\n".join(lines))

    def collapse(self) -> None:
        self.expanded = False
