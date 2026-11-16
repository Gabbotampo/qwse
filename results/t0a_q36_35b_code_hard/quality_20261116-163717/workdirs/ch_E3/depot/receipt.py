from .pricing import line_total, subtotal, total, discount, coupon_value


def render(order):
    rows = [f"{l.sku:<10}{l.qty:>4} x {l.unit_cents:>7} = {line_total(l):>8}" for l in order.lines]
    rows.append(f"{'SUBTOTAL':<26}{subtotal(order):>8}")
    
    d = discount(order)
    if d > 0:
        rows.append(f"{'DISCOUNT':<26}{-d:>8}")
        
    c = coupon_value(order)
    if c > 0:
        rows.append(f"{'COUPON':<26}{-c:>8}")
        
    rows.append(f"{'TOTAL':<26}{total(order):>8}")
    return "\n".join(rows)
