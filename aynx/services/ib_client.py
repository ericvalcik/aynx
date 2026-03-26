"""Interactive Brokers connection wrapper using ib_async.

Not yet implemented — will be wired up after the UI shell is complete.
"""

from __future__ import annotations


class IBClient:
    """Placeholder for the real IB connection."""

    def __init__(self, host: str = "127.0.0.1", port: int = 7497, client_id: int = 1):
        self.host = host
        self.port = port
        self.client_id = client_id
        self.connected = False

    async def connect(self) -> None:
        raise NotImplementedError("IBClient not yet implemented — use MockClient")

    async def disconnect(self) -> None:
        raise NotImplementedError
