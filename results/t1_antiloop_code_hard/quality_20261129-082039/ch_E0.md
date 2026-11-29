FILE: depot/models.py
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
        if category not in pricing.TAX_RATES:
            raise ValueError("unknown category")
        self.lines.append(Line(sku, unit_cents, qty, category))
```

FILE: depot/pricing.py
```python
from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {'tools': 22, 'food': 22, 'books': 10}


def line_total(line):
    return line.unit_cents * line.qty


def line_tax(line):
    rate = TAX_RATES[line.category]
    # Calculate tax in cents, rounded half up to the nearest cent
    tax_decimal = Decimal(line_total(line)) * Decimal(rate) / Decimal(100)
    return int(tax_decimal.quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    return sum(line_tax(l) for l in order.lines)


def total(order):
    return subtotal(order) + tax(order)
```

FILE: depot/receipt.py
```python
from .pricing import line_total, subtotal, tax, total


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    rows.append(f"{'TAX':<26}{tax(order):>8}")
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
```