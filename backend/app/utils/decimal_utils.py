from decimal import Decimal, ROUND_HALF_UP


def to_decimal(value) -> Decimal:
    """Convert any numeric value to Decimal safely."""
    if isinstance(value, Decimal):
        return value
    if value is None:
        return Decimal("0")
    return Decimal(str(value))


def round_financial(value: Decimal, places: int = 6) -> Decimal:
    """Round a Decimal to specified places using banker's rounding."""
    quantize_str = "0." + "0" * places
    return value.quantize(Decimal(quantize_str), rounding=ROUND_HALF_UP)


def calculate_return(current: Decimal, previous: Decimal) -> Decimal:
    """Calculate simple return: (current - previous) / previous."""
    if previous == 0:
        return Decimal("0")
    return round_financial((current - previous) / previous)


def safe_divide(numerator: Decimal, denominator: Decimal) -> Decimal:
    """Safe division that returns 0 if denominator is 0."""
    if denominator == 0:
        return Decimal("0")
    return numerator / denominator
