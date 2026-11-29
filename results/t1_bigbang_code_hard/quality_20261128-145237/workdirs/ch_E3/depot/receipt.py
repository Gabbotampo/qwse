from .pricing import line_total, subtotal, discount, coupon_value, total


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    if discount(order) != 0:
        rows.append(f"{'DISCOUNT':<26}{-discount(order):>8}")
    if coupon_value(order) != 0:
        rows.append(f"{'COUPON':<26}{-coupon_value(order):>8}")
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
