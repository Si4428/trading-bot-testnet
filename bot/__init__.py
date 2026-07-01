"""
Trading Bot package for Binance Futures Testnet.

Modules:
    client.py          -> wraps the python-binance Client, handles auth + testnet config
    orders.py           -> order placement logic (Market, Limit, Stop-Limit)
    validators.py        -> CLI input validation
    logging_config.py    -> sets up structured logging to file + console
"""
