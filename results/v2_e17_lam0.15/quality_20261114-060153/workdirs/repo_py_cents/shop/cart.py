from shop.models import Item


class Cart:
    def __init__(self):
        self.items: list[Item] = []

    def add(self, sku: str, price: float, qty: int = 1) -> None:
        # Convert price from euros to cents, rounded to the nearest integer
        unit_price_cents = round(price * 100)
        self.items.append(Item(sku=sku, unit_price_cents=unit_price_cents, qty=qty))

    def total_cents(self) -> int:
        return sum(i.unit_price_cents * i.qty for i in self.items)
