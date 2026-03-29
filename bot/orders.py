from __future__ import annotations

from typing import Any

from bot.client import BinanceFuturesClient, BinanceClientError, NetworkError
from bot.logging_config import setup_logging
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logging()


def _build_order_summary(symbol, side, order_type, quantity, price=None, stop_price=None) -> str:
    parts = [
        f"  Symbol    : {symbol}",
        f"  Side      : {side}",
        f"  Type      : {order_type}",
        f"  Quantity  : {quantity}",
    ]
    if price:
        parts.append(f"  Price     : {price}")
    if stop_price:
        parts.append(f"  Stop Price: {stop_price}")
    return "\n".join(parts)


def _print_order_response(data: dict) -> None:
    print("\n  -- Order Response ----------------------")
    fields = [
        ("orderId",     "Order ID"),
        ("status",      "Status"),
        ("executedQty", "Executed Qty"),
        ("avgPrice",    "Avg Price"),
        ("price",       "Limit Price"),
        ("type",        "Type"),
        ("side",        "Side"),
        ("symbol",      "Symbol"),
        ("origQty",     "Orig Qty"),
        ("timeInForce", "Time In Force"),
    ]
    for key, label in fields:
        val = data.get(key)
        if val not in (None, "", "0", "0.00000000"):
            print(f"  {label:<15}: {val}")
    print()


def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float | str,
) -> dict[str, Any]:
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type("MARKET")
    quantity = validate_quantity(quantity)

    print("\n  -- Order Request -----------------------")
    print(_build_order_summary(symbol, side, order_type, quantity))

    logger.info("Placing MARKET order | symbol=%s side=%s qty=%s", symbol, side, quantity)
    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            type=order_type,
            quantity=quantity,
        )
    except (BinanceClientError, NetworkError) as exc:
        logger.error("Order failed: %s", exc)
        raise

    logger.info("MARKET order success | orderId=%s status=%s", response.get("orderId"), response.get("status"))
    _print_order_response(response)
    return response


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float | str,
    price: float | str,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type("LIMIT")
    quantity = validate_quantity(quantity)
    price = validate_price(price, order_type)

    print("\n  -- Order Request -----------------------")
    print(_build_order_summary(symbol, side, order_type, quantity, price=price))

    logger.info(
        "Placing LIMIT order | symbol=%s side=%s qty=%s price=%s tif=%s",
        symbol, side, quantity, price, time_in_force,
    )
    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            type=order_type,
            quantity=quantity,
            price=price,
            timeInForce=time_in_force,
        )
    except (BinanceClientError, NetworkError) as exc:
        logger.error("Order failed: %s", exc)
        raise

    logger.info("LIMIT order success | orderId=%s status=%s", response.get("orderId"), response.get("status"))
    _print_order_response(response)
    return response


def place_stop_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float | str,
    price: float | str,
    stop_price: float | str,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type("STOP_LIMIT")
    quantity = validate_quantity(quantity)
    price = validate_price(price, order_type)
    stop_price = validate_stop_price(stop_price, order_type)

    print("\n  -- Order Request -----------------------")
    print(_build_order_summary(symbol, side, order_type, quantity, price=price, stop_price=stop_price))

    logger.info(
        "Placing STOP_LIMIT order | symbol=%s side=%s qty=%s price=%s stopPrice=%s",
        symbol, side, quantity, price, stop_price,
    )
    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            type="STOP",
            quantity=quantity,
            price=price,
            stopPrice=stop_price,
            timeInForce=time_in_force,
        )
    except (BinanceClientError, NetworkError) as exc:
        logger.error("Order failed: %s", exc)
        raise

    logger.info("STOP_LIMIT order success | orderId=%s status=%s", response.get("orderId"), response.get("status"))
    _print_order_response(response)
    return response
