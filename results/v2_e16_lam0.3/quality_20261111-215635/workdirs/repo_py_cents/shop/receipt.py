from shop.cart import Cart


def render(cart: Cart) -> str:
    lines = []
    for i in cart.items:
        # Format unit price as euros with 2 decimal places
        lines.append(f"{i.sku} x{i.qty} {i.unit_price_cents / 100:.2f}")
    # Format total as euros with 2 decimal places
    lines.append(f"TOTAL {cart.total_cents() / 100:.2f}")
    return "\n".join(lines)
