"""
Order placement logic. This is where the actual "place a Market/Limit/
Stop-Limit order" calls happen. cli.py calls into this file; this file
calls into client.py.
"""

import logging
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger("trading_bot")


class OrderManager:
    def __init__(self, binance_client):
        """
        binance_client: an instance of bot.client.BinanceFuturesTestnetClient
        """
        self.client = binance_client.get_raw_client()

    def _log_request(self, order_type: str, params: dict):
        logger.info(f"Placing {order_type} order | request={params}")

    def _log_response(self, order_type: str, response: dict):
        logger.info(
            f"{order_type} order response | "
            f"orderId={response.get('orderId')} "
            f"status={response.get('status')} "
            f"executedQty={response.get('executedQty')} "
            f"avgPrice={response.get('avgPrice', 'N/A')}"
        )

    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict:
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
        }
        self._log_request("MARKET", params)
        try:
            response = self.client.futures_create_order(**params)
            self._log_response("MARKET", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error(f"MARKET order failed | request={params} | error={exc}")
            raise
        except Exception as exc:
            logger.error(f"Unexpected error placing MARKET order | error={exc}")
            raise

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> dict:
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "quantity": quantity,
            "price": price,
            "timeInForce": "GTC",  # Good-Til-Canceled: stays open until filled or cancelled
        }
        self._log_request("LIMIT", params)
        try:
            response = self.client.futures_create_order(**params)
            self._log_response("LIMIT", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error(f"LIMIT order failed | request={params} | error={exc}")
            raise
        except Exception as exc:
            logger.error(f"Unexpected error placing LIMIT order | error={exc}")
            raise

    def place_stop_limit_order(
        self, symbol: str, side: str, quantity: float, price: float, stop_price: float
    ) -> dict:
        """
        Bonus order type. A STOP_LIMIT order only becomes an active LIMIT
        order once the market price crosses `stop_price` — useful for
        stop-losses or breakout entries.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "quantity": quantity,
            "price": price,
            "stopPrice": stop_price,
            "timeInForce": "GTC",
        }
        self._log_request("STOP_LIMIT", params)
        try:
            response = self.client.futures_create_order(**params)
            self._log_response("STOP_LIMIT", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error(f"STOP_LIMIT order failed | request={params} | error={exc}")
            raise
        except Exception as exc:
            logger.error(f"Unexpected error placing STOP_LIMIT order | error={exc}")
            raise
