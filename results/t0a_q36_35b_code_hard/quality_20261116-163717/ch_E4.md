FILE: market/pricing.py
```python
from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {'toys': 22, 'food': 4, 'tools': 5}


def line_total(line):
    return line.unit_cents * line.qty


def line_tax(line):
    rate = TAX_RATES.get(line.category)
    if rate is None:
        raise ValueError(f"no tax rate for category {line.category}")
    # Calculate tax: total * rate / 100, rounded half up to the cent
    # Using Decimal for precise rounding
    total_cents = Decimal(line_total(line))
    rate_decimal = Decimal(rate)
    tax_cents = (total_cents * rate_decimal / Decimal(100)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    return int(tax_cents)


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    return sum(line_tax(l) for l in order.lines)


def total(order):
    return subtotal(order) + tax(order)
```