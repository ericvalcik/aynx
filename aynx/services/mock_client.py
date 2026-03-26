"""Mock data client for UI development without TWS/IB Gateway."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Position:
    symbol: str
    quantity: float
    avg_cost: float
    last_price: float
    currency: str = "USD"

    @property
    def market_value(self) -> float:
        return self.quantity * self.last_price

    @property
    def unrealized_pnl(self) -> float:
        return self.quantity * (self.last_price - self.avg_cost)

    @property
    def pnl_pct(self) -> float:
        cost_basis = self.quantity * self.avg_cost
        if cost_basis == 0:
            return 0.0
        return (self.unrealized_pnl / cost_basis) * 100

    @property
    def day_change(self) -> float:
        return self.last_price * random.uniform(-0.03, 0.03)

    @property
    def day_change_pct(self) -> float:
        if self.last_price == 0:
            return 0.0
        return (self.day_change / self.last_price) * 100


@dataclass
class Quote:
    symbol: str
    last: float
    bid: float
    ask: float
    high: float
    low: float
    open: float
    close: float
    volume: int

    @property
    def change(self) -> float:
        return self.last - self.close

    @property
    def change_pct(self) -> float:
        if self.close == 0:
            return 0.0
        return (self.change / self.close) * 100


@dataclass
class AccountSummary:
    net_liquidation: float = 0.0
    total_cash: float = 0.0
    buying_power: float = 0.0
    realized_pnl: float = 0.0
    unrealized_pnl: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))


MOCK_POSITIONS = [
    Position("AAPL", 150, 142.50, 189.84),
    Position("MSFT", 80, 285.30, 420.15),
    Position("GOOGL", 45, 105.20, 174.68),
    Position("AMZN", 60, 128.90, 186.43),
    Position("NVDA", 200, 45.10, 131.87),
    Position("META", 100, 175.40, 503.28),
    Position("TSLA", 75, 195.60, 248.92),
    Position("JPM", 120, 135.80, 198.47),
    Position("V", 90, 218.40, 279.35),
    Position("UNH", 30, 482.10, 527.63),
    Position("HD", 55, 298.70, 362.18),
    Position("PG", 110, 142.30, 168.54),
]

MOCK_WATCHLIST_QUOTES = [
    Quote("AAPL", 189.84, 189.80, 189.88, 191.20, 187.45, 188.10, 187.90, 52_340_100),
    Quote("MSFT", 420.15, 420.10, 420.20, 422.80, 417.30, 418.50, 418.20, 18_920_400),
    Quote("GOOGL", 174.68, 174.65, 174.72, 176.10, 173.20, 174.00, 173.80, 21_450_300),
    Quote("AMZN", 186.43, 186.40, 186.48, 188.90, 184.60, 185.20, 185.00, 35_670_800),
    Quote("NVDA", 131.87, 131.82, 131.92, 134.50, 129.40, 130.10, 129.80, 48_230_600),
    Quote("META", 503.28, 503.20, 503.35, 508.40, 498.70, 500.10, 499.60, 14_560_200),
    Quote("TSLA", 248.92, 248.85, 249.00, 255.30, 244.10, 246.50, 245.80, 62_890_100),
    Quote("JPM", 198.47, 198.42, 198.52, 200.10, 196.80, 197.30, 197.10, 8_450_300),
    Quote("GS", 468.32, 468.25, 468.40, 472.80, 464.50, 466.10, 465.70, 2_340_500),
    Quote("BAC", 37.84, 37.82, 37.87, 38.20, 37.45, 37.60, 37.50, 32_120_400),
]


class MockClient:
    """Fake IB client that returns hardcoded data for UI development."""

    def __init__(self) -> None:
        self.connected = True

    async def connect(self) -> None:
        self.connected = True

    async def disconnect(self) -> None:
        self.connected = False

    async def get_positions(self) -> list[Position]:
        return MOCK_POSITIONS

    async def get_account_summary(self) -> AccountSummary:
        positions = MOCK_POSITIONS
        net_liq = sum(p.market_value for p in positions) + 48_320.55
        unrealized = sum(p.unrealized_pnl for p in positions)
        return AccountSummary(
            net_liquidation=net_liq,
            total_cash=48_320.55,
            buying_power=96_641.10,
            realized_pnl=12_847.32,
            unrealized_pnl=unrealized,
        )

    async def get_watchlist_quotes(self) -> list[Quote]:
        return MOCK_WATCHLIST_QUOTES

    async def get_quote(self, symbol: str) -> Quote | None:
        for q in MOCK_WATCHLIST_QUOTES:
            if q.symbol == symbol:
                return q
        return None
