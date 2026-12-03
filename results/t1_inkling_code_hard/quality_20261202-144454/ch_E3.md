FILE: depot/models.py
```python
from dataclasses import dataclass, field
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
    coupon: str = None

    def add(self, sku, unit_cents, qty, category):
        if qty <= 0 or unit_cents < 0:
            raise ValueError("bad line")
        self.lines.append(Line(sku, unit_cents, qty, category))

    def apply_coupon(self, code):
        if code not in COUPONS:
            raise ValueError("unknown coupon")
        self.coupon = code
```
FILE: depot/pricing.py
```python
from decimal import Decimal, ROUND_HALF_UP

COUPONS = {'VIP': 150, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 20000:
        rate = Decimal('0.10')
    elif sub >= 3000:
        rate = Decimal('0.05')
    else:
        return 0
    return int((Decimal(sub) * rate).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def coupon_value(order):
    if order.coupon is None:
        return 0
    cents = COUPONS.get(order.coupon, 0)
    if cents <= 0:
        return 0
    remaining = subtotal(order) - discount(order)
    return min(cents, max(0, remaining))


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
```
FILE: depot/receipt.py
```python
from .pricing import line_total, subtotal, total, discount, coupon_value


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    discount_amount = discount(order)
    if discount_amount:
        rows.append(f"{'DISCOUNT':<26}{-discount_amount:>8}")
    coupon_amount = coupon_value(order)
    if coupon_amount:
        rows.append(f"{'COUPON':<26}{-coupon_amount:>8}")
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
```