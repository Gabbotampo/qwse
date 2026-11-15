"""Money helpers. All amounts are handled as integer cents internally."""
from decimal import Decimal, ROUND_HALF_UP


def to_cents(amount) -> int:
    """Convert a decimal amount (str, int, float or Decimal) to integer cents, rounding half up."""
    d = Decimal(str(amount))
    return int((d * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def from_cents(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def percent_of(cents: int, percent) -> int:
    """Return percent% of cents, rounded half up to the cent."""
    value = Decimal(cents) * Decimal(str(percent)) / 100
    return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))
