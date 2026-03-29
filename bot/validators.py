from __future__ import annotations

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


class ValidationError(ValueError):
    pass


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()

    if not symbol or not symbol.isalnum():
        raise ValidationError(f"Invalid symbol '{symbol}'. Example: BTCUSDT")

    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValidationError(f"Side must be BUY or SELL, got '{side}'")

    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(f"Invalid order type '{order_type}'")

    return order_type


def validate_quantity(quantity: str | float) -> float:
    try:
        qty = float(quantity)
    except:
        raise ValidationError(f"Quantity should be a number, got '{quantity}'")

    if qty <= 0:
        raise ValidationError("Quantity must be greater than 0")

    return qty


def validate_price(price: str | float | None, order_type: str) -> float | None:
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None:
            raise ValidationError("Price is required for this order type")

        try:
            p = float(price)
        except:
            raise ValidationError(f"Invalid price '{price}'")

        if p <= 0:
            raise ValidationError("Price must be positive")

        return p

    return None


def validate_stop_price(stop_price: str | float | None, order_type: str) -> float | None:
    if order_type == "STOP_LIMIT":
        if stop_price is None:
            raise ValidationError("Stop price is required")

        try:
            sp = float(stop_price)
        except:
            raise ValidationError(f"Invalid stop price '{stop_price}'")

        if sp <= 0:
            raise ValidationError("Stop price must be positive")

        return sp

    return None