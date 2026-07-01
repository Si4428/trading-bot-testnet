"""
Input validation for CLI arguments.

Every function here either returns the cleaned-up value, or raises a
ValueError with a human-readable message. cli.py catches that ValueError
and prints a friendly error instead of crashing with a traceback.
"""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}

# Very light symbol check: 5-12 uppercase letters, e.g. BTCUSDT, ETHUSDT
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,15}$")


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValueError(
            f"Invalid symbol '{symbol}'. Expected format like 'BTCUSDT' or 'ETHUSDT'."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number, got '{quantity}'.")
    if quantity <= 0:
        raise ValueError(f"Quantity must be greater than 0, got {quantity}.")
    return quantity


def validate_price(price, order_type: str):
    """
    Price is required for LIMIT and STOP_LIMIT orders, and must not be
    supplied (or is simply ignored) for MARKET orders.
    """
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None:
            raise ValueError(f"Price is required for {order_type} orders.")
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValueError(f"Price must be a number, got '{price}'.")
        if price <= 0:
            raise ValueError(f"Price must be greater than 0, got {price}.")
        return price
    return None


def validate_stop_price(stop_price, order_type: str):
    """Required only for the bonus STOP_LIMIT order type."""
    if order_type == "STOP_LIMIT":
        if stop_price is None:
            raise ValueError("Stop price is required for STOP_LIMIT orders.")
        try:
            stop_price = float(stop_price)
        except (TypeError, ValueError):
            raise ValueError(f"Stop price must be a number, got '{stop_price}'.")
        if stop_price <= 0:
            raise ValueError(f"Stop price must be greater than 0, got {stop_price}.")
        return stop_price
    return None
