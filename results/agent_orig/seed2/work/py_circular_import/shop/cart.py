from shop.models import Product
from shop.pricing import cheapest, price_with_vat


class Cart:
    def __init__(self):
        self.items = []

    def add(self, product: Product, qty: int = 1) -> None:
        self.items.append((product, qty))

    def total_gross(self) -> int:
        return sum(price_with_vat(p.net_cents * q) for p, q in self.items)

    def cheapest_item(self) -> Product:
        return cheapest([p for p, _ in self.items])
