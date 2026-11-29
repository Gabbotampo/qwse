`shop/models.py`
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
    coupon: str = None

    def add(self, sku, unit_cents, qty, category):
        if qty <= 0 or unit_cents < 0:
            raise ValueError("bad line")
        self.lines.append(Line(sku, unit_cents, qty, category))

    def apply_coupon(self, code):
        if code not in COUPONS:
            raise ValueError(f"unknown coupon: {code}")
        self.coupon = code
```

`shop/pricing.py`
```python
from collections import abspath
from math import floor, ceil

COUPONS = {'FRIEND': 300, 'WELCOME': 300}

DISCOUNT_RATES = [
    (15000, 12),
    (5000, 5),
]


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    amount = subtotal(order)
    for threshold, rate in DISCOUNT_RATES:
        if amount >= threshold:
            # Round half up to the cent.
            return floor(amount * rate / 100 + 0.5)
    return 0


def coupon_value(order):
    if order.coupon is None:
        return 0
    value = COUPONS[order.coupon]
    # The coupon can never reduce the bill below zero.
    return min(value, subtotal(order) - discount(order))


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
```

`shop/receipt.py`
```python
from .pricing import line_total, subtotal, total, discount, coupon_value


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    if discount(order):
        rows.append(f"{'DISCOUNT':<26}{-discount(order):>8}")
    if coupon_value(order):
        rows.append(f"{'COUPON':<26}{-coupon_value(order):>8}")
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
```