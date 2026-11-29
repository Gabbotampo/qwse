from .pricing import line_total, subtotal, total, discount, coupon_value


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    
    disc = discount(order)
    if disc != 0:
        rows.append(f"{'DISCOUNT':<26}{-disc:>8}")
        
    coup = coupon_value(order)
    if coup != 0:
        rows.append(f"{'COUPON':<26}{-coup:>8}")
        
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
