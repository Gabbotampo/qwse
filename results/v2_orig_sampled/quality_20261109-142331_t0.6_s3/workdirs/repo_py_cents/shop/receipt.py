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
