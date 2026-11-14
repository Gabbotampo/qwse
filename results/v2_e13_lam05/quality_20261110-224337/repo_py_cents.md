I need to fix the package so that prices are stored as integer cents correctly rounded and the receipt shows euros with 2 decimals. Let me analyze the issues:

1. In `cart.py`, the `add` method receives prices in euros as floats but stores them directly as cents without conversion.
2. In `receipt.py`, the formatting is correct, but we need to ensure the values are properly converted to cents first.

Let me fix these files:

FILE: shop/cart.py
```python
from shop.models import Item


class Cart:
    def __init__(self):
        self.items: list[Item] = []

    def add(self, sku: str, price: float, qty: int = 1) -> None:
        # Convert price from euros to cents and round to nearest cent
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
        # Format price as euros with 2 decimal places
        price_euros = i.unit_price_cents / 100
        lines.append(f"{i.sku} x{i.qty} {price_euros:.2f}")
    # Format total as euros with 2 decimal places
    total_euros = cart.total_cents() / 100
    lines.append(f"TOTAL {total_euros:.2f}")
    return "\n".join(lines)
```