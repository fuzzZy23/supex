"""Command line interface for the minimal SuperEx client."""
from __future__ import annotations

import argparse
import json
import os
import sys
from decimal import Decimal, InvalidOperation
from typing import Iterable, Optional

from .client import SuperExClient


def _parse_decimal(value: str, *, field: str) -> str:
    try:
        decimal = Decimal(value)
    except InvalidOperation as exc:  # pragma: no cover - argument parsing guard
        raise argparse.ArgumentTypeError(f"{field} must be a decimal number") from exc
    if decimal <= 0:
        raise argparse.ArgumentTypeError(f"{field} must be greater than zero")
    text = format(decimal, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Place a limit order on SuperEx")
    parser.add_argument("symbol", help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("side", choices=("buy", "sell"), help="Order side")
    parser.add_argument("price", type=lambda v: _parse_decimal(v, field="price"), help="Limit price")
    parser.add_argument(
        "quantity",
        type=lambda v: _parse_decimal(v, field="quantity"),
        help="Quantity to trade",
    )
    parser.add_argument(
        "--api-key",
        dest="api_key",
        default=os.getenv("SUPEREX_API_KEY"),
        help="SuperEx API key (defaults to SUPEREX_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        dest="api_secret",
        default=os.getenv("SUPEREX_API_SECRET"),
        help="SuperEx API secret (defaults to SUPEREX_API_SECRET env var)",
    )
    parser.add_argument(
        "--passphrase",
        dest="passphrase",
        default=os.getenv("SUPEREX_API_PASSPHRASE"),
        help="SuperEx API passphrase if your API key requires it",
    )
    parser.add_argument(
        "--client-order-id",
        dest="client_order_id",
        help="Optional custom order identifier",
    )
    parser.add_argument(
        "--time-in-force",
        dest="time_in_force",
        default="GTC",
        help="Order time-in-force policy (default: GTC)",
    )
    parser.add_argument(
        "--base-url",
        dest="base_url",
        default=os.getenv("SUPEREX_API_BASE_URL", "https://api.superex.com"),
        help="Override the SuperEx API base URL",
    )
    parser.add_argument(
        "--timeout",
        dest="timeout",
        type=float,
        default=float(os.getenv("SUPEREX_API_TIMEOUT", "10")),
        help="HTTP request timeout in seconds (default: 10)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the payload that would be sent without calling the API",
    )
    return parser


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.api_key or not args.api_secret:
        parser.error("API key and secret are required. Set SUPEREX_API_KEY/SUPEREX_API_SECRET or use --api-key/--api-secret.")

    client = SuperExClient(
        api_key=args.api_key,
        api_secret=args.api_secret,
        passphrase=args.passphrase,
        base_url=args.base_url,
        timeout=args.timeout,
    )

    if args.dry_run:
        payload = {
            "symbol": args.symbol,
            "price": args.price,
            "vol": args.quantity,
            "side": args.side,
            "type": "limit",
            "timeInForce": args.time_in_force,
        }
        if args.client_order_id:
            payload["clientOrderId"] = args.client_order_id
        print(json.dumps(payload, indent=2))
        return 0

    response = client.place_limit_order(
        symbol=args.symbol,
        price=args.price,
        quantity=args.quantity,
        side=args.side,
        client_order_id=args.client_order_id,
        time_in_force=args.time_in_force,
    )

    print(json.dumps(response, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":  # pragma: no cover - script entry point
    sys.exit(main())
