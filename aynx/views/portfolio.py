"""Portfolio positions table view."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.widgets import DataTable, Static
from textual.containers import Vertical
from textual.widget import Widget

from aynx.services.mock_client import MockClient, Position


def _fmt_money(val: float) -> str:
    return f"${val:,.2f}"


def _fmt_pct(val: float) -> str:
    sign = "+" if val >= 0 else ""
    return f"{sign}{val:.2f}%"


def _fmt_pnl(val: float) -> str:
    sign = "+" if val >= 0 else ""
    return f"{sign}${val:,.2f}"


class AccountHeader(Widget):
    """Shows account summary numbers above the table."""

    DEFAULT_CSS = """
    AccountHeader {
        height: 3;
        padding: 0 1;
        background: $surface;
        border-bottom: solid $primary-background;

        Horizontal {
            height: 3;
        }

        .acct-label {
            color: $text-muted;
        }

        .acct-value {
            text-style: bold;
        }
    }
    """

    def compose(self) -> ComposeResult:
        yield Static("", id="acct-summary")

    async def refresh_summary(self, client: MockClient) -> None:
        summary = await client.get_account_summary()
        text = (
            f"  Net Liq: [bold]{_fmt_money(summary.net_liquidation)}[/]"
            f"    Cash: {_fmt_money(summary.total_cash)}"
            f"    Buying Power: {_fmt_money(summary.buying_power)}"
            f"    Day P&L: {_fmt_pnl(summary.realized_pnl)}"
            f"    Unrealized: {_fmt_pnl(summary.unrealized_pnl)}"
            f"    [dim]{summary.timestamp}[/]"
        )
        self.query_one("#acct-summary", Static).update(text)


class PortfolioView(Widget):
    """Main portfolio positions table."""

    DEFAULT_CSS = """
    PortfolioView {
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
            yield AccountHeader()
            yield DataTable(id="portfolio-table", cursor_type="row", zebra_stripes=True)

    async def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns(
            "Symbol", "Qty", "Avg Cost", "Last", "Mkt Value",
            "Day Chg", "Day %", "P&L", "P&L %",
        )
        await self._load_positions()
        header = self.query_one(AccountHeader)
        await header.refresh_summary(self.client)

    async def _load_positions(self) -> None:
        table = self.query_one(DataTable)
        positions = await self.client.get_positions()
        for p in positions:
            table.add_row(
                p.symbol,
                str(int(p.quantity)),
                _fmt_money(p.avg_cost),
                _fmt_money(p.last_price),
                _fmt_money(p.market_value),
                _fmt_pnl(p.day_change),
                _fmt_pct(p.day_change_pct),
                _fmt_pnl(p.unrealized_pnl),
                _fmt_pct(p.pnl_pct),
                key=p.symbol,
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
            "qty": row[1],
            "avg_cost": row[2],
            "last": row[3],
            "mkt_value": row[4],
            "day_chg": row[5],
            "day_chg_pct": row[6],
            "pnl": row[7],
            "pnl_pct": row[8],
            "currency": "USD",
        }
