# -*- coding: utf-8 -*-
from __future__ import annotations

import os
import sys
import argparse

from bot.client import BinanceFuturesClient, BinanceClientError, NetworkError
from bot.logging_config import setup_logging
from bot.orders import place_limit_order, place_market_order, place_stop_limit_order
from bot.validators import ValidationError

logger = setup_logging()

BANNER = """

   Binance Futures Testnet -- Trading Bot CLI
   USDT-M Perpetuals

"""


def get_client() -> BinanceFuturesClient:
    api_key = os.environ.get("BINANCE_TESTNET_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET", "").strip()
    if not api_key or not api_secret:
        print(
            "\n[ERROR] Missing API credentials.\n"
            "Set environment variables:\n"
            "  $env:BINANCE_TESTNET_API_KEY    = 'your_key'\n"
            "  $env:BINANCE_TESTNET_API_SECRET = 'your_secret'\n"
        )
        sys.exit(1)
    return BinanceFuturesClient(api_key, api_secret)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit SELL:
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

  Stop-Limit BUY:
    python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 65000 --stop-price 64500
        """,
    )
    parser.add_argument("--symbol",     required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",       required=True, choices=["BUY", "SELL"], help="Order side")
    parser.add_argument("--type",       required=True, choices=["MARKET", "LIMIT", "STOP_LIMIT"],
                        dest="order_type", help="Order type")
    parser.add_argument("--quantity",   required=True, type=float, help="Order quantity")
    parser.add_argument("--price",      type=float, default=None, help="Limit price (required for LIMIT/STOP_LIMIT)")
    parser.add_argument("--stop-price", type=float, default=None, dest="stop_price",
                        help="Stop trigger price (required for STOP_LIMIT)")
    parser.add_argument("--tif",        default="GTC", choices=["GTC", "IOC", "FOK"],
                        help="Time in force for LIMIT orders (default: GTC)")
    parser.add_argument("--log-level",  default="INFO", choices=["DEBUG", "INFO", "WARNING"],
                        help="Logging verbosity (default: INFO)")
    return parser


def main() -> None:
    print(BANNER)
    parser = build_parser()
    args = parser.parse_args()

    setup_logging(args.log_level)

    logger.info(
        "CLI invoked | symbol=%s side=%s type=%s qty=%s price=%s stop=%s",
        args.symbol, args.side, args.order_type, args.quantity, args.price, args.stop_price,
    )

    client = get_client()

    try:
        if args.order_type == "MARKET":
            place_market_order(client, args.symbol, args.side, args.quantity)

        elif args.order_type == "LIMIT":
            place_limit_order(client, args.symbol, args.side, args.quantity, args.price, args.tif)

        elif args.order_type == "STOP_LIMIT":
            place_stop_limit_order(
                client, args.symbol, args.side, args.quantity,
                args.price, args.stop_price, args.tif,
            )

        print("  [SUCCESS] Order placed successfully.\n")
        logger.info("Order placed successfully.")

    except ValidationError as exc:
        print(f"\n  [VALIDATION ERROR] {exc}\n")
        logger.warning("Validation error: %s", exc)
        sys.exit(2)

    except BinanceClientError as exc:
        print(f"\n  [API ERROR] {exc}\n")
        logger.error("API error: %s", exc)
        sys.exit(3)

    except NetworkError as exc:
        print(f"\n  [NETWORK ERROR] {exc}\n")
        logger.error("Network error: %s", exc)
        sys.exit(4)

    except Exception as exc:
        print(f"\n  [UNEXPECTED ERROR] {exc}\n")
        logger.exception("Unexpected error: %s", exc)
        sys.exit(5)


if __name__ == "__main__":
    main()
