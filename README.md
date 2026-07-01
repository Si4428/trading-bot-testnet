# Simplified Trading Bot — Binance Futures Testnet (USDT-M)

A small CLI-based Python application that places **Market**, **Limit**, and
(bonus) **Stop-Limit** orders on the Binance USDT-M Futures Testnet, with
input validation, structured logging, and clean error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py           # Binance client wrapper (auth + testnet config)
    orders.py            # order placement logic (Market / Limit / Stop-Limit)
    validators.py         # CLI input validation
    logging_config.py     # logging setup (file + console)
  cli.py                  # CLI entry point
  requirements.txt
  .env.example
  README.md
  logs/
    trading_bot.log       # created automatically on first run
```

## Setup

### 1. Get Binance Futures Demo Trading API keys

> **Note:** Binance retired the old standalone `testnet.binancefuture.com`
> website (the one with GitHub login) and replaced it with **Demo Trading**,
> which now lives inside a regular Binance account. If you were sent to that
> old testnet link and it wouldn't load, that's why — use the steps below instead.

1. Create/log in to a normal Binance account at https://www.binance.com (a regular email/phone sign-up — no GitHub account needed, and no KYC/identity verification required just to use Demo Trading).
2. Go to **[More] → [Demo Trading]** in the top nav, or visit https://demo.binance.com/futures directly, and click **[Start Demo Trading]**. This gives you a virtual Futures balance to trade with (resettable any time from the Assets page).
3. While still inside Demo Trading, open **API Management**: click your account icon (top right) → **API Management**, or go directly to https://www.binance.com/en/my/settings/api-management.
4. Click **[Create API]**, name the key (e.g. "trading-bot"), and generate it. This produces a **Demo Trading** key/secret pair — separate from your real account's live API keys, so there's zero risk to real funds.
5. Copy the API Key and Secret Key immediately; the secret is only shown once.

### 2. Clone this repo and install dependencies
```bash
git clone <your-repo-url>
cd trading_bot
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Add your API credentials
```bash
cp .env.example .env
```
Then open `.env` and paste in your testnet API key and secret:
```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```
The `.env` file is git-ignored, so your keys are never committed.

## How to Run

### Place a Market order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a Limit order
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

### Place a Stop-Limit order (bonus feature)
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 --price 65000 --stop-price 64500
```

Each run prints:
- an **order request summary** (what's about to be sent)
- the **order response** (`orderId`, `status`, `executedQty`, `avgPrice`)
- a clear **success / failure** message

All requests, responses, and errors are also written to `logs/trading_bot.log`
with timestamps, so you have an audit trail without re-running anything.

## Assumptions

- This bot targets **USDT-M Futures** only (not Coin-M futures, not Spot).
- Only three order types are supported: MARKET, LIMIT, and STOP_LIMIT (bonus).
  OCO/TWAP/Grid were not implemented to keep scope tight, given the ~60 minute
  estimate for this task.
- Quantity and price precision (e.g. BTCUSDT requires quantity in steps of
  0.001) is assumed to already match exchange rules — the bot validates that
  inputs are positive numbers, but does not auto-round to each symbol's exact
  tick/step size. In a production version, this would be fetched from the
  `/fapi/v1/exchangeInfo` endpoint and enforced automatically.
- `timeInForce="GTC"` (Good-Til-Canceled) is used for LIMIT and STOP_LIMIT
  orders since the task didn't specify a particular time-in-force policy.
- API keys are read from environment variables (via a `.env` file), never
  hardcoded, and never logged.

## Error Handling

- **Invalid input** (bad symbol format, invalid side/type, non-numeric or
  non-positive quantity/price, missing price on a LIMIT order) is caught
  before any network call is made, and prints a clear `[INPUT ERROR]` message.
- **API errors** (e.g. insufficient testnet balance, invalid symbol on
  Binance's side, bad API key) are caught from `BinanceAPIException` /
  `BinanceRequestException`, logged with full detail, and surfaced to the
  user as `[ORDER FAILED]`.
- **Network failures** (timeouts, connection errors) are caught by the same
  exception handling in `orders.py` and logged rather than crashing the
  program with a raw traceback.

## Notes on Logging

`logs/trading_bot.log` captures every order attempt: the exact parameters
sent to Binance, the full response (or the error, if it failed). This same
file is used for both MARKET and LIMIT order runs — just look for the
`MARKET order` / `LIMIT order` lines with their timestamps to find each one.
