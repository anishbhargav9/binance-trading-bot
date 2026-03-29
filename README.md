# Binance Futures Testnet Trading Bot

This is a simple Python CLI tool I built to place orders on the Binance USDT-M Futures Testnet.
It supports market, limit, and stop-limit orders.

The idea was to keep things straightforward and easy to run from the command line.

---

## Project Structure

```
binance-trading-bot/
  bot/
    __init__.py
    client.py          # handles API requests
    orders.py          # order execution logic
    validators.py      # input checks
    logging_config.py  # logging setup
  cli.py               # main entry point
  logs/                # log files (created automatically)
  requirements.txt
  README.md
```

---

## Setup

### 1. Requirements

* Python 3.9 or above
* Binance Futures Testnet account

You can create one here:
https://testnet.binancefuture.com

---

### 2. Get API Keys

* Go to the testnet website
* Open **API Keys** section
* Generate a new key
* Copy API key and secret

---

### 3. Install Dependencies

```bash
python -m venv .venv
```

Activate virtual environment:

**Windows (PowerShell):**

```bash
.venv\Scripts\Activate.ps1
```

Then install:

```bash
pip install -r requirements.txt
```

---

### 4. Set Environment Variables

**Windows (PowerShell):**

```bash
$env:BINANCE_TESTNET_API_KEY = "your_api_key"
$env:BINANCE_TESTNET_API_SECRET = "your_secret_key"
```

Make sure these are set before running the script.

---

## How to Run

### Market Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

---

### Limit Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 60000
```

```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500
```

---

### Stop-Limit Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 65000 --stop-price 64500
```

---

### Extra Options

Enable debug logs:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-level DEBUG
```

Custom time-in-force:

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 60000 --tif IOC
```

---

## Sample Output

```
-- Order Request -----------------------
Symbol    : BTCUSDT
Side      : BUY
Type      : MARKET
Quantity  : 0.001

-- Order Response ----------------------
Order ID       : 123456789
Status         : FILLED
Executed Qty   : 0.001
Avg Price      : 64230.50

Order placed successfully
```

---

## Logs

Logs are saved in:

```
logs/trading_bot.log
```

* File size is limited (auto-rotates)
* Includes API calls, responses, and errors

---

## Notes

* This works only on Binance Futures **Testnet**
* No real money is involved
* API keys are read from environment variables (not hardcoded)
* Default time-in-force is `GTC` for limit orders

---

## Why I Built This

I wanted a simple way to interact with Binance Futures from the command line and understand how order placement works using APIs.

This project also helped me practice:

* API integration
* input validation
* logging
* CLI tools in Python

---

## Future Improvements (if I continue this)

* Add position tracking
* Add websocket support for live data
* Better error messages
* Basic strategy automation

---

That’s it. Feel free to try it out or modify it.
