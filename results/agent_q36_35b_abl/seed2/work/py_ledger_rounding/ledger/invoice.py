from .money import from_cents, percent_of


class Invoice:
    def __init__(self, catalog, tax_percent=22, discount_percent=0):
        self.catalog = catalog
        self.tax_percent = tax_percent
        self.discount_percent = discount_percent
        self.lines = []

    def add(self, sku: str, qty: int = 1) -> None:
        if qty <= 0:
            raise ValueError("quantity must be positive")
        self.lines.append((sku, qty, self.catalog.price_cents(sku)))

    def subtotal(self) -> int:
        return sum(qty * price for _, qty, price in self.lines)

    def discount(self) -> int:
        return percent_of(self.subtotal(), self.discount_percent)

    def tax(self) -> int:
        return percent_of(self.subtotal() - self.discount(), self.tax_percent)

    def total(self) -> int:
        return self.subtotal() - self.discount() + self.tax()

    def render(self) -> str:
        rows = [f"{sku:10} x{qty:<3} {from_cents(price * qty):>10}" for sku, qty, price in self.lines]
        rows += [f"{'subtotal':15}{from_cents(self.subtotal()):>10}",
                 f"{'discount':15}{from_cents(-self.discount()):>10}",
                 f"{'tax':15}{from_cents(self.tax()):>10}",
                 f"{'total':15}{from_cents(self.total()):>10}"]
        return "\n".join(rows)
