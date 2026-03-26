"""Watchlist quotes table view."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.widgets import DataTable
from textual.containers import Vertical
from textual.widget import Widget

from aynx.services.mock_client import MockClient


def _fmt(val: float, prefix: str = "$") -> str:
    return f"{prefix}{val:,.2f}"


def _fmt_pct(val: float) -> str:
    sign = "+" if val >= 0 else ""
    return f"{sign}{val:.2f}%"


def _fmt_chg(val: float) -> str:
    sign = "+" if val >= 0 else ""
    return f"{sign}${val:,.2f}"


def _fmt_vol(val: int) -> str:
    if val >= 1_000_000:
        return f"{val / 1_000_000:.1f}M"
    if val >= 1_000:
        return f"{val / 1_000:.1f}K"
    return str(val)


class WatchlistView(Widget):
    """Watchlist quotes table."""

    DEFAULT_CSS = """
    WatchlistView {
        height: 1fr;

        DataTable {
            height: 1fr;
        }
    }
    """

    def __init__(self, client: MockClient) -> None:
        super().__init__()
        self.client = client

    def compose(self) -> ComposeResult:
        with Vertical():
            yield DataTable(id="watchlist-table", cursor_type="row", zebra_stripes=True)

    async def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns(
            "Symbol", "Last", "Bid", "Ask", "Change", "Chg %",
            "Open", "High", "Low", "Volume",
        )
        await self._load_quotes()

    async def _load_quotes(self) -> None:
        table = self.query_one(DataTable)
        quotes = await self.client.get_watchlist_quotes()
        for q in quotes:
            table.add_row(
                q.symbol,
                _fmt(q.last),
                _fmt(q.bid),
                _fmt(q.ask),
                _fmt_chg(q.change),
                _fmt_pct(q.change_pct),
                _fmt(q.open),
                _fmt(q.high),
                _fmt(q.low),
                _fmt_vol(q.volume),
                key=q.symbol,
            )

    def get_selected_row_data(self) -> dict | None:
        table = self.query_one(DataTable)
        if table.row_count == 0:
            return None
        try:
            row_key, _ = table.coordinate_to_cell_key(table.cursor_coordinate)
            row = table.get_row(row_key)
        except Exception:
            return None
        return {
            "symbol": row[0],
            "last": row[1],
            "bid": row[2],
            "ask": row[3],
            "change": row[4],
            "change_pct": row[5],
            "open": row[6],
            "high": row[7],
            "low": row[8],
            "volume": row[9],
        }
