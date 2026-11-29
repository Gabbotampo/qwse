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
