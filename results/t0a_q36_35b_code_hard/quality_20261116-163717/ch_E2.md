FILE: shop/pricing.py
```python
from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {'toys': 0, 'food': 4, 'books': 0}


def line_total(line):
    return line.unit_cents * line.qty


def line_tax(line):
    rate = TAX_RATES.get(line.category)
    if rate is None:
        raise ValueError(f"Unknown category: {line.category}")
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

FILE: shop/models.py
```python
from dataclasses import dataclass, field


@dataclass
class Line:
    sku: str
    unit_cents: int
    qty: int
    category: str


@dataclass
class Order:
    customer: str
    lines: list = field(default_factory=list)

    def add(self, sku, unit_cents, qty, category):
        if qty <= 0 or unit_cents < 0:
            raise ValueError("bad line")
        # Check if category has a rate in pricing.TAX_RATES
        from .pricing import TAX_RATES
        if category not in TAX_RATES:
            raise ValueError(f"Unknown category: {category}")
        self.lines.append(Line(sku, unit_cents, qty, category))
```

FILE: shop/receipt.py
```python
from .pricing import line_total, subtotal, total, tax


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    rows.append(f"{'TAX':<26}{tax(order):>8}")
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
```