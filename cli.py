
"""
!/usr/bin/env python3
"""
from __future__ import annotations

import argparse
import os
import sys
from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import ValidationError

load_dotenv()
logger = setup_logger("trading_bot.cli")

GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"


def _color(text: str, code: str) -> str:
    return f"{code}{text}{RESET}" if sys.stdout.isatty() else text


def _get_client() -> BinanceClient:
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        logger.warning("API keys missing — consider using --mock mode")

    return BinanceClient(api_key or "dummy", api_secret or "dummy")


# ---------------- COMMANDS ---------------- #

def cmd_place(args: argparse.Namespace) -> None:
    client = _get_client()

    print(_color(f"\n{'─'*52}", CYAN))
    print(_color("  ORDER REQUEST SUMMARY", BOLD))
    print(_color(f"{'─'*52}", CYAN))
    print(f"  Symbol     : {args.symbol.upper()}")
    print(f"  Side       : {args.side.upper()}")
    print(f"  Order Type : {args.type.upper()}")
    print(f"  Quantity   : {args.quantity}")
    if args.price:
        print(f"  Price      : {args.price}")
    if args.stop_price:
        print(f"  Stop Price : {args.stop_price}")
    print(_color(f"{'─'*52}\n", CYAN))

    try:
        result = place_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=str(args.quantity),
            price=str(args.price) if args.price else None,
            stop_price=str(args.stop_price) if args.stop_price else None,
            mock=args.mock   # 🔥 important
        )

    except ValidationError as exc:
        print(_color(f"✘ Validation Error: {exc}", YELLOW))
        sys.exit(1)

    except BinanceClientError as exc:
        print(_color(f"✘ API Error: {exc}", RED))
        sys.exit(1)

    except Exception as exc:
        print(_color(f"✘ Unexpected error: {exc}", RED))
        sys.exit(1)

    print(_color("  ORDER RESPONSE", BOLD))
    print(result.summary())
    print(_color(f"\n✔ Order placed successfully! Order ID: {result.order_id}", GREEN))


# ---------------- PARSER ---------------- #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Trading Bot CLI")

    sub = parser.add_subparsers(dest="command")
    sub.required = True

    place_p = sub.add_parser("place")
    place_p.add_argument("--symbol", required=True)
    place_p.add_argument("--side", required=True)
    place_p.add_argument("--type", required=True)
    place_p.add_argument("--quantity", required=True, type=float)
    place_p.add_argument("--price", type=float)
    place_p.add_argument("--stop-price", dest="stop_price", type=float)

    # 🔥 NEW FLAG
    place_p.add_argument("--mock", action="store_true", help="Use mock mode")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "place":
        cmd_place(args)


if __name__ == "__main__":
    main()