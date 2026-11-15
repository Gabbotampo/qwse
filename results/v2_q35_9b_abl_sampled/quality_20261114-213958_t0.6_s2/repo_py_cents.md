FILE: `shop/cart.py`
```python
from shop.models import Item


class Cart:
    def __init__(self):
        self.items: list[Item] = []

    def add(self, sku: str, price: float, qty: int = 1) -> None:
        # Round the float price to the nearest integer cent
        self.items.append(Item(sku=sku, unit_price_cents=round(price * 100), qty=qty))

    def total_cents(self) -> int:
        return sum(i.unit_price_cents * i.qty for i in self.items)
```

FILE: `shop/receipt.py`
```python
from shop.cart import Cart


def render(cart: Cart) -> str:
    lines = []
    for i in cart.items:
        # Convert stored cents back to float with 2 decimals for display
        lines.append(f"{i.sku} x{i.qty} {i.unit_price_cents / 100:.2f}")
    # Convert total cents back to float with 2 decimals for display
    lines.append(f"TOTAL {cart.total_cents() / 100:.2f}")
    return "\n".join(lines)
```