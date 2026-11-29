Three files change: `pricing.py`, `models.py`, and `receipt.py`.

`pricing.py`:
- Adds `TAX_RATES`, a required argument for `tax()`, and a `total()` that adds tax.
- `tax()` rounds each line's tax half up to the cent and sums the lines.
- `total()` raises `ValueError` if any line's category has no rate.

`models.py`:
- `Order.add()` now checks the category against `TAX_RATES` and raises `ValueError` if it's missing.

`receipt.py`:
- Inserts a `TAX` row between `SUBTOTAL` and `TOTAL`, using the same formatting.

```FILE: depot/pricing.py
"""Pricing: line totals, subtotals, tax and order totals."""

from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {'tools': 22, 'food': 22, 'books': 10}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    """Return the order's sales tax, rounding each line's tax half up to the cent."""
    total = 0
    for line in order.lines:
        if line.category not in TAX_RATES:
            raise ValueError(f"no tax rate for category {line.category!r}")
        rate = Decimal(TAX_RATES[line.category])
        total += Decimal(line_total(line) * rate / 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return total


def total(order):
    return subtotal(order) + tax(order)
```

```FILE: depot/models.py
from dataclasses import dataclass, field

from .pricing import TAX_RATES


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
        if category not in TAX_RATES:
            raise ValueError(f"unknown category {category!r}")
        self.lines.append(Line(sku, unit_cents, qty, category))
```

```FILE: depot/receipt.py
from .pricing import line_total, subtotal, tax, total


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    rows.append(f"{'TAX':<26}{tax(order):>8}")
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
```