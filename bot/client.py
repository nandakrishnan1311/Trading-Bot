"""
Binance Futures Testnet REST client.
Handles authentication (HMAC-SHA256 signing) and raw HTTP calls.
"""
from __future__ import annotations

import hashlib
import hmac
import time
import urllib.parse
from typing import Any

import requests

from bot.logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
RECV_WINDOW = 5000  # ms

logger = setup_logger("trading_bot.client")


class BinanceClientError(Exception):
    """Raised for Binance API-level errors (non-2xx or error code in body)."""

    def __init__(self, message: str, code: int | None = None):
        super().__init__(message)
        self.code = code


class BinanceClient:
    """
    Thin wrapper around Binance Futures Testnet REST API.
    All signed endpoints automatically append timestamp + signature.
    """

    def __init__(self, api_key: str, api_secret: str, timeout: int = 10):
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")
        self._api_key = api_key
        self._api_secret = api_secret
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self._api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _sign(self, params: dict) -> dict:
        """Append timestamp and HMAC-SHA256 signature to params."""
        params["timestamp"] = int(time.time() * 1000)
        params["recvWindow"] = RECV_WINDOW
        query_string = urllib.parse.urlencode(params)
        signature = hmac.new(
            self._api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _handle_response(self, response: requests.Response) -> dict:
        """Parse response, raise BinanceClientError on failure."""
        logger.debug("HTTP %s %s", response.status_code, response.url)
        logger.debug("Response body: %s", response.text[:2000])

        try:
            data = response.json()
        except ValueError:
            response.raise_for_status()
            raise BinanceClientError("Non-JSON response from Binance.")

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            # Binance returns error dicts like {"code": -1121, "msg": "..."}
            raise BinanceClientError(
                f"Binance error {data['code']}: {data.get('msg', 'Unknown error')}",
                code=data["code"],
            )

        if not response.ok:
            raise BinanceClientError(
                f"HTTP {response.status_code}: {response.text[:500]}"
            )

        return data

    def _get(self, path: str, params: dict | None = None, signed: bool = False) -> Any:
        params = params or {}
        if signed:
            params = self._sign(params)
        logger.debug("GET %s params=%s", path, {k: v for k, v in params.items() if k != "signature"})
        resp = self._session.get(f"{BASE_URL}{path}", params=params, timeout=self._timeout)
        return self._handle_response(resp)

    def _post(self, path: str, params: dict | None = None, signed: bool = False) -> Any:
        params = params or {}
        if signed:
            params = self._sign(params)
        logger.debug("POST %s params=%s", path, {k: v for k, v in params.items() if k != "signature"})
        resp = self._session.post(f"{BASE_URL}{path}", data=params, timeout=self._timeout)
        return self._handle_response(resp)

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def ping(self) -> bool:
        """Test connectivity to the Binance Futures Testnet."""
        try:
            self._get("/fapi/v1/ping")
            logger.info("Ping successful — Binance Futures Testnet is reachable.")
            return True
        except Exception as exc:
            logger.error("Ping failed: %s", exc)
            return False

    def get_server_time(self) -> int:
        """Return Binance server time (ms)."""
        data = self._get("/fapi/v1/time")
        return data["serverTime"]

    def get_account_info(self) -> dict:
        """Return futures account information."""
        return self._get("/fapi/v2/account", signed=True)

    def get_exchange_info(self, symbol: str | None = None) -> dict:
        """Return exchange info (symbol filters, precision etc.)."""
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._get("/fapi/v1/exchangeInfo", params=params)

    def place_order(self, **kwargs) -> dict:
        """
        Place a futures order. All keyword args are passed directly as
        Binance API parameters (symbol, side, type, quantity, price, …).
        Returns the raw order response dict.
        """
        logger.info("Placing order: %s", kwargs)
        result = self._post("/fapi/v1/order", params=kwargs, signed=True)
        logger.info("Order response: %s", result)
        return result

    def get_open_orders(self, symbol: str | None = None) -> list:
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._get("/fapi/v1/openOrders", params=params, signed=True)

    def get_order(self, symbol: str, order_id: int) -> dict:
        return self._get(
            "/fapi/v1/order",
            params={"symbol": symbol, "orderId": order_id},
            signed=True,
        )
