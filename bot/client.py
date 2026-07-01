"""
Thin wrapper around python-binance's Client, pointed at Binance Futures
Demo Trading (USDT-M) — the environment that replaced the old, separate
GitHub-login "Futures Testnet" website.

Binance retired the standalone testnet.binancefuture.com site (with its
GitHub OAuth login) in favor of "Demo Trading", which lives inside a
regular Binance account. The underlying REST API is unchanged in spirit —
same order types, same response shape — just a new base URL and a new
way to generate keys (see README "Setup" section). python-binance's
Client class has a dedicated `demo=True` flag for this.

Keeping this separate from orders.py means: if Binance changes their
SDK, or you ever want to swap python-binance for raw `requests` calls,
you only touch this one file.
"""

import os
import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger("trading_bot")

# Current (2026) Binance Futures Demo Trading REST base URL.
# The old testnet.binancefuture.com endpoint is deprecated.
FUTURES_DEMO_BASE_URL = "https://demo-fapi.binance.com/fapi"


class BinanceFuturesTestnetClient:
    def __init__(self, api_key: str = None, api_secret: str = None):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "as environment variables or in a .env file."
            )

        try:
            # demo=True points python-binance at the Futures Demo Trading
            # environment (demo-fapi.binance.com) rather than production.
            self.client = Client(self.api_key, self.api_secret, demo=True)
            # Explicit override kept as a safety net in case a future
            # library version changes its internal demo URL default.
            self.client.FUTURES_URL = FUTURES_DEMO_BASE_URL
            logger.debug("Binance Futures Demo Trading client initialized.")
        except Exception as exc:
            logger.error(f"Failed to initialize Binance client: {exc}")
            raise

    def get_raw_client(self) -> Client:
        return self.client

    def ping(self) -> bool:
        """Simple connectivity/auth check. Useful to call once at startup."""
        try:
            self.client.futures_ping()
            logger.debug("Ping to Binance Futures Testnet successful.")
            return True
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error(f"Ping failed: {exc}")
            return False
