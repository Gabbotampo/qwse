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

    def add(self, sku, unit_cents, qty, category):
        if qty <= 0 or unit_cents < 0:
            raise ValueError("bad line")
        # Check if category has a tax rate defined in pricing module
        from .pricing import TAX_RATES
        if category not in TAX_RATES:
            raise ValueError(f"no tax rate for category: {category}")
        self.lines.append(Line(sku, unit_cents, qty, category))
