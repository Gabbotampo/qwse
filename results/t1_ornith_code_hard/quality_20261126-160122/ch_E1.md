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
    coupon: str | None = None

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
from decimal import ROUND_HALF_UP, Decimal

COUPONS = {'FRIEND': 300, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 15000:
        rate = Decimal(12) / Decimal(100)
    elif sub >= 5000:
        rate = Decimal(5) / Decimal(100)
    else:
        return 0
    return int((Decimal(sub) * rate).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def coupon_value(order):
    return min(discount(order) and subtotal(order) - discount(order), COUPONS.get(order.coupon or "", 0))


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
```

FILE: shop/receipt.py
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