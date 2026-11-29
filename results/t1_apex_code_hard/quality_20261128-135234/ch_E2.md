Three files change: `pricing.py`, `models.py`, and `receipt.py`.

`pricing.py`:
- Adds `TAX_RATES`, a dict mapping category to its rate in percent.
- Adds `tax_line(line)`, which returns that line's tax rounded half up to the cent.
- Adds `tax(order)`, which sums the tax over every line.
- Changes `total(order)` to return `subtotal(order) + tax(order)`.

`models.py`:
- `Order.add` now checks the category against `pricing.TAX_RATES` and raises `ValueError` if the category is missing.

`receipt.py`:
- Imports `tax` and adds a `TAX` row between `SUBTOTAL` and `TOTAL`, formatted the same way as the other rows.

FILE: shop/pricing.py
```python
from shop.models import Order


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax_line(line):
    rate = TAX_RATES[line.category]
    return round(line_total(line) * rate / 100, 0)


def tax(order):
    return sum(tax_line(l) for l in order.lines)


def total(order):
    return subtotal(order) + tax(order)
```

FILE: shop/models.py
```python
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
            raise ValueError(f"no tax rate for category {category!r}")
        self.lines.append(Line(sku, unit_cents, qty, category))
```

FILE: shop/receipt.py
```python
from .pricing import line_total, subtotal, tax, total


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    rows.append(f"{'TAX':<26}{tax(order):>8}")
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
```