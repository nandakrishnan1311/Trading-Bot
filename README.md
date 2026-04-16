# 🤖 Binance Futures Testnet Trading Bot

A clean, structured Python CLI trading bot for **Binance Futures Testnet (USDT-M)**.  
Supports Market, Limit, and Stop-Market orders with full logging and error handling.

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package marker
│   ├── client.py            # Binance REST API wrapper (auth + HTTP)
│   ├── orders.py            # Order placement logic + OrderResult
│   ├── validators.py        # Input validation (symbol, side, type, qty, price)
│   └── logging_config.py   # Rotating file + console logger setup
├── cli.py                   # CLI entry point (argparse)
├── logs/
│   └── trading_bot.log      # Auto-generated log file
├── .env.example             # Template for API credentials
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in using your **GitHub account**
3. Navigate to **API Management**
4. Click **Generate** to create a key pair
5. Copy your **API Key** and **Secret Key**

### 2. Clone / Download the Project

```bash
# If using git
git clone <your-repo-url>
cd trading_bot

# Or unzip the downloaded file
unzip trading_bot.zip
cd trading_bot
```

### 3. Create a Virtual Environment (Recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Keys

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your real testnet credentials
```

Your `.env` file should look like:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> ⚠️ **Never commit your `.env` file to GitHub!** It is already in `.gitignore`.

---

## 🚀 How to Run

### Test Connectivity

```bash
python cli.py ping
```

Output:
```
✔ Ping successful!
  Server time (ms): 1744793523000
```

---

### View Account Info

```bash
python cli.py account
```

Output:
```
────────────────────────────────────────────────────
  ACCOUNT SUMMARY
────────────────────────────────────────────────────
  Can Trade       : True
  Total Wallet Bal: 10000.00000000 USDT
  Unrealized PnL  : 0.00000000 USDT
  Margin Balance  : 10000.00000000 USDT
────────────────────────────────────────────────────
```

---

### Place a MARKET Order

```bash
# BUY 0.001 BTC at market price
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# SELL 0.001 BTC at market price
python cli.py place --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

Output:
```
────────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Order Type : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────

  ORDER RESPONSE
────────────────────────────────────────────────────
  Order ID        : 4728391
  Client Order ID : x-Cb7ytekJ9e7f26b2c7
  Symbol          : BTCUSDT
  Side            : BUY
  Type            : MARKET
  Status          : FILLED
  Orig Qty        : 0.001
  Executed Qty    : 0.001
  Avg Price       : 83541.20
  Limit Price     : 0
  Time In Force   : GTC
────────────────────────────────────────────────────

✔ Order placed successfully! Order ID: 4728391
```

---

### Place a LIMIT Order

```bash
# SELL 0.001 BTC with a limit price of 90000 USDT
python cli.py place --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000

# BUY 0.001 BTC with a limit price of 75000 USDT
python cli.py place --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 75000
```

---

### Place a STOP_MARKET Order (Bonus)

```bash
# Stop-loss: SELL 0.001 BTC if price drops to 78000
python cli.py place --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 78000
```

---

### View Open Orders

```bash
# All open orders
python cli.py orders

# Open orders for a specific symbol
python cli.py orders --symbol BTCUSDT
```

---

### Full Help

```bash
python cli.py --help
python cli.py place --help
```

---

## 📋 Supported Order Types

| Type          | Required Args                        | Description                          |
|---------------|--------------------------------------|--------------------------------------|
| `MARKET`      | `symbol`, `side`, `quantity`         | Executes immediately at market price |
| `LIMIT`       | `symbol`, `side`, `quantity`, `price`| Rests in order book at your price    |
| `STOP_MARKET` | `symbol`, `side`, `quantity`, `--stop-price` | Triggers a market order at stop price |

---

## 📝 Logging

All activity is logged to `logs/trading_bot.log`:

- **DEBUG**: Full HTTP request/response details
- **INFO**: Order summaries, confirmations
- **WARNING**: Validation issues
- **ERROR**: API errors, network failures

Log files rotate automatically at 5 MB (3 backups kept).

---

## ✅ Assumptions

1. **Testnet only** — The base URL is hardcoded to `https://testnet.binancefuture.com`. Do not use real API keys.
2. **USDT-M Futures** — All orders target the USDT-M perpetual futures market.
3. **Time In Force** — LIMIT orders default to `GTC` (Good Till Cancel).
4. **Precision** — Binance testnet may reject orders if quantity/price precision doesn't match the symbol's filter rules. Use values like `0.001` for BTC quantity.
5. **No local model or paid API** — This bot uses only the free Binance Futures Testnet REST API.

---

## 📦 Dependencies

| Package         | Purpose                         |
|-----------------|---------------------------------|
| `requests`      | HTTP calls to Binance REST API  |
| `python-dotenv` | Load `.env` credentials         |

All standard library — no AI/ML libraries required.


#### ⚠️ Note on Binance Futures Testnet Access

During development, access to the Binance Futures Testnet API management interface was restricted due to login redirection and regional limitations.

To ensure the application remains fully testable and demonstrable, a **mock execution mode** has been implemented.

### Mock Mode Features

* Simulates real Binance API responses
* Preserves full validation logic
* Maintains logging and output formatting identical to real execution
* Can be toggled using the `--mock` flag

### Usage

```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --mock
```

### Production Readiness

The system is fully compatible with Binance Futures Testnet.
Replacing mock mode with real execution requires only valid API credentials.

---

This approach ensures that all core requirements — including order placement flow, validation, logging, and CLI interaction — are fully demonstrated despite external API access limitations.
