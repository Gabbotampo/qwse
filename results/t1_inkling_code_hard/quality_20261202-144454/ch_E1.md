FILE: shop/models.py
```python
from dataclasses import dataclass, field
from typing import Optional

from .pricing import COUPONS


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
    coupon: Optional[str] = None

    def add(self, sku, unit_cents, qty, category):
        if qty <= 0 or unit_cents < 0:
            raise ValueError("bad line")
        self.lines.append(Line(sku, unit_cents, qty, category))

    def apply_coupon(self, code):
        if code not in COUPONS:
            raise ValueError("unknown coupon")
        self.coupon = code
```

FILE: shop/pricing.py
```python
from decimal import Decimal, ROUND_HALF_UP

COUPONS = {'FRIEND': 300, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    s = subtotal(order)
    if s >= 15000:
        rate = Decimal('0.12')
    elif s >= 5000:
        rate = Decimal('0.05')
    else:
        return 0
    return int((Decimal(s) * rate).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def coupon_value(order):
    if not order.coupon:
        return 0
    try:
        cents = COUPONS[order.coupon]
    except KeyError:
        raise ValueError("unknown coupon") from None
    return min(cents, subtotal(order) - discount(order))


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
```

FILE: shop/receipt.py
```python
from .pricing import line_total, subtotal, total, discount, coupon_value


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    d = discount(order)
    if d:
        rows.append(f"{'DISCOUNT':<26}{-d:>8}")
    c = coupon_value(order)
    if c:
        rows.append(f"{'COUPON':<26}{-c:>8}")
    rows.append