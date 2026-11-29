FILE: market/pricing.py
```python
TAX_RATES = {'toys': 22, 'food': 4, 'tools': 5}


def line_total(line):
    return line.unit_cents * line.qty


def line_tax(line):
    rate = TAX_RATES.get(line.category)
    if rate is None:
        raise ValueError(f"no tax rate for category {line.category}")
    # Round half up to the cent
    # Using integer arithmetic: (total * rate + 50) // 100
    return (line_total(line) * rate + 50) // 100


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    return sum(line_tax(l) for l in order.lines)


def total(order):
    return subtotal(order) + tax(order)
```

FILE: market/models.py
```python
from dataclasses import dataclass, field
from market.pricing import TAX_RATES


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
            raise ValueError(f"no tax rate for category {category}")
        self.lines.append(Line(sku, unit_cents, qty, category))
```

FILE: market/receipt.py
```python
from .pricing import line_total, subtotal, total, tax


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    rows.append(f"{'TAX':<26}{tax(order):>8}")
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
```