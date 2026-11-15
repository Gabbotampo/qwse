from shop.cart import Cart


def render(cart: Cart) -> str:
    lines = []
    for i in cart.items:
        # Convert stored cents back to float with 2 decimals for display
        lines.append(f"{i.sku} x{i.qty} {i.unit_price_cents / 100:.2f}")
    # Convert total cents back to float with 2 decimals for display
    lines.append(f"TOTAL {cart.total_cents() / 100:.2f}")
    return "\n".join(lines)
