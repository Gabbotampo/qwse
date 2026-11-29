from .pricing import line_total, subtotal, total, discount, coupon_value


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    disc = discount(order)
    if disc:
        rows.append(f"{'DISCOUNT':<26}{-disc:>8}")
    coupon = coupon_value(order)
    if coupon:
        rows.append(f"{'COUPON':<26}{-coupon:>8}")
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
