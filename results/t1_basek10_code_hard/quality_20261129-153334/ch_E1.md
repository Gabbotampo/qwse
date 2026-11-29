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
    coupon: str = None

    def add(self, sku, unit_cents, qty, category):
        if qty <= 0 or unit_cents < 0:
            raise ValueError("bad line")
        self.lines.append(Line(sku, unit_cents, qty, category))

    def apply_coupon(self, code):
        from .pricing import COUPONS
        if code not in COUPONS:
            raise ValueError(f"unknown coupon code: {code}")
        self.coupon = code
```

FILE: shop/pricing.py
```python
import math

COUPONS = {'FRIEND': 300, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 15000:
        rate = 12
    elif sub >= 5000:
        rate = 5
    else:
        return 0
    # Round half up to the cent
    # discount_cents = sub * rate / 100
    # To round half up: floor(x + 0.5)
    discount_cents = math.floor(sub * rate / 100 + 0.5)
    return discount_cents


def coupon_value(order):
    if order.coupon is None:
        return 0
    val = COUPONS[order.coupon]
    sub = subtotal(order)
    disc = discount(order)
    max_val = sub - disc
    return min(val, max_val)


def total(order):
    sub = subtotal(order)
    disc = discount(order)
    coup = coupon_value(order)
    return sub - disc - coup
```

FILE: shop/receipt.py
```python
from .pricing import line_total, subtotal, total, discount, coupon_value


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    
    disc = discount(order)
    if disc != 0:
        rows.append(f"{'DISCOUNT':<26}{-disc:>8}")
        
    coup = coupon_value(order)
    if coup != 0:
        rows.append(f"{'COUPON':<26}{-coup:>8}")
        
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
```