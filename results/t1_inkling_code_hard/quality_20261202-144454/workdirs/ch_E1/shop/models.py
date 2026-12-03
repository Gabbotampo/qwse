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
