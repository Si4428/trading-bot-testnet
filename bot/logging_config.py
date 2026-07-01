"""
Centralized logging setup.

Everything the bot does — the request it sends, the response it gets back,
and any errors — gets written to logs/trading_bot.log AND printed to the
console. One log file is used for both order types (MARKET and LIMIT),
so submitting "log files from at least one MARKET order and one LIMIT order"
just means: run the bot once for each, and both runs will already be inside
this same log file with clear timestamps.
"""

import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "trading_bot.log")


def setup_logger(name: str = "trading_bot") -> logging.Logger:
    """
    Creates (or returns, if already created) a logger that writes to both
    a rotating log file and the console.
    """
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger(name)

    # Avoid attaching duplicate handlers if this function is called more than once
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler -> keeps full DEBUG detail, rotates at 2MB so the file never grows forever
    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=2_000_000, backupCount=3)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler -> only INFO and above, so the terminal isn't noisy
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
