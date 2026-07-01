#!/usr/bin/env python3
"""
CLI entry point for the trading bot.

Usage examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
    python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 --price 65000 --stop-price 64500
"""

import argparse
import sys

from dotenv import load_dotenv

from bot.logging_config import setup_logger
from bot.client import BinanceFuturesTestnetClient
from bot.orders import OrderManager
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)

logger = setup_logger()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Simplified Trading Bot for Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--type", required=True, dest="order_type", help="MARKET, LIMIT, or STOP_LIMIT"
    )
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.01")
    parser.add_argument(
        "--price", required=False, default=None, help="Required for LIMIT / STOP_LIMIT orders"
    )
    parser.add_argument(
        "--stop-price",
        required=False,
        default=None,
        dest="stop_price",
        help="Required for STOP_LIMIT orders only",
    )
    return parser


def main():
    load_dotenv()  # reads BINANCE_API_KEY / BINANCE_API_SECRET from a .env file if present

    parser = build_parser()
    args = parser.parse_args()

    # ---- 1. Validate all user input up front ----
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValueError as ve:
        logger.error(f"Input validation failed: {ve}")
        print(f"\n[INPUT ERROR] {ve}\n")
        sys.exit(1)

    # ---- 2. Print a clear summary of what we're about to do ----
    print("\n===== ORDER REQUEST SUMMARY =====")
    print(f"Symbol       : {symbol}")
    print(f"Side         : {side}")
    print(f"Order Type   : {order_type}")
    print(f"Quantity     : {quantity}")
    if price is not None:
        print(f"Price        : {price}")
    if stop_price is not None:
        print(f"Stop Price   : {stop_price}")
    print("==================================\n")

    # ---- 3. Connect to Binance Futures Testnet ----
    try:
        binance_client = BinanceFuturesTestnetClient()
    except ValueError as ve:
        logger.error(f"Client setup failed: {ve}")
        print(f"\n[CONFIG ERROR] {ve}\n")
        sys.exit(1)

    order_manager = OrderManager(binance_client)

    # ---- 4. Place the order ----
    try:
        if order_type == "MARKET":
            response = order_manager.place_market_order(symbol, side, quantity)
        elif order_type == "LIMIT":
            response = order_manager.place_limit_order(symbol, side, quantity, price)
        elif order_type == "STOP_LIMIT":
            response = order_manager.place_stop_limit_order(
                symbol, side, quantity, price, stop_price
            )
        else:
            # Should be unreachable because validate_order_type already restricts this,
            # but kept as a safeguard.
            raise ValueError(f"Unsupported order type: {order_type}")

    except Exception as exc:
        print(f"\n[ORDER FAILED] {exc}\n")
        sys.exit(1)

    # ---- 5. Print a clear response summary ----
    print("===== ORDER RESPONSE =====")
    print(f"Order ID       : {response.get('orderId')}")
    print(f"Status         : {response.get('status')}")
    print(f"Executed Qty   : {response.get('executedQty')}")
    print(f"Avg Price      : {response.get('avgPrice', 'N/A')}")
    print("===========================")
    print("\n✅ SUCCESS: Order placed on Binance Futures Testnet.\n")


if __name__ == "__main__":
    main()
