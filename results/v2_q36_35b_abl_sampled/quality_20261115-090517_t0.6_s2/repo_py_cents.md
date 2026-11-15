FILE: shop/cart.py
```python
from shop.models import Item
import math


class Cart:
    def __init__(self):
        self.items: list[Item] = []

    def add(self, sku: str, price: float, qty: int = 1) -> None:
        # Convert float euros to integer cents using round to handle floating point precision issues
        # e.g., 0.35 euro -> 35 cents
        unit_price_cents = round(price * 100)
        self.items.append(Item(sku=sku, unit_price_cents=unit_price_cents, qty=qty))

    def total_cents(self) -> int:
        return sum(i.unit_price_cents * i.qty for i in self.items)
```