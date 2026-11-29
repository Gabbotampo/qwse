FILE: shop/pricing.py
```python
TAX_RATES = {'toys': 0, 'food': 4, 'books': 0}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    from decimal import Decimal, ROUND_HALF_UP

    total = Decimal(0)
    for line in order.lines:
        rate = TAX_RATES.get(line.category)
        if rate is None:
            raise ValueError(f"no tax rate for category {line.category!r}")
        line_tax = (Decimal(line_total(line)) * Decimal(rate) / Decimal(100)).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )
        total += line_tax
    return int(total)


def total(order):
    return subtotal(order) + tax(order)
```