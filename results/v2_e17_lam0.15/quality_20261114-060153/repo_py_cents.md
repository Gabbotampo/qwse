FILE: shop/models.py
```python
from dataclasses import dataclass


@dataclass
class Item:
    sku: str
    unit_price_cents: int
    qty: int
```

FILE: shop/cart.py
```python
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
```

FILE: shop/receipt.py
```python
from shop.cart import Cart


def render(cart: Cart) -> str:
    lines = []
    for i in cart.items:
        # Format unit price as euros with 2 decimal places
        unit_price_euros = i.unit_price_cents / 100
        lines.append(f"{i.sku} x{i.qty} {unit_price_euros:.2f}")
    # Format total as euros with 2 decimal places
    total_euros = cart.total_cents() / 100
    lines.append(f"TOTAL {total_euros:.2f}")
    return "\n".join(lines)
```