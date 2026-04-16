from __future__ import annotations

from typing import Any
from bot.client import BinanceClient
from bot.logging_config import setup_logger
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("trading_bot.orders")


class OrderResult:
    def __init__(self, raw: dict):
        self.raw = raw
        self.order_id = raw.get("orderId", 0)
        self.symbol = raw.get("symbol", "")
        self.side = raw.get("side", "")
        self.order_type = raw.get("type", "")
        self.status = raw.get("status", "")
        self.orig_qty = raw.get("origQty", "")
        self.executed_qty = raw.get("executedQty", "")
        self.avg_price = raw.get("avgPrice", "0")
        self.price = raw.get("price", "0")
        self.time_in_force = raw.get("timeInForce", "")
        self.client_order_id = raw.get("clientOrderId", "")

    def summary(self) -> str:
        return "\n".join([
            "─" * 52,
            f"  Order ID        : {self.order_id}",
            f"  Symbol          : {self.symbol}",
            f"  Side            : {self.side}",
            f"  Type            : {self.order_type}",
            f"  Status          : {self.status}",
            f"  Executed Qty    : {self.executed_qty}",
            f"  Avg Price       : {self.avg_price}",
            "─" * 52,
        ])


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
    stop_price: str | None = None,
    mock: bool = False,   # 🔥 NEW
) -> OrderResult:

    # ---------- Validation ----------
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    qty = validate_quantity(quantity)
    prc = validate_price(price, order_type)
    sprc = validate_stop_price(stop_price, order_type)

    logger.info("Placing order (mock=%s)", mock)

    # ---------- MOCK MODE ----------
    if mock:
        logger.info("MOCK MODE ENABLED")

        raw = {
            "orderId": 999999,
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "status": "FILLED",
            "origQty": str(qty),
            "executedQty": str(qty),
            "avgPrice": prc if prc else "50000",
            "price": prc if prc else "0",
            "timeInForce": "GTC",
            "clientOrderId": "mock_order_123",
        }

    # ---------- REAL API ----------
    else:
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": qty,
        }

        if order_type == "LIMIT":
            params["price"] = prc
            params["timeInForce"] = "GTC"

        if order_type == "STOP_MARKET":
            params["stopPrice"] = sprc

        raw = client.place_order(**params)

    return OrderResult(raw)