import math

COUPONS = {'FRIEND': 300, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 15000:
        return round_half_up(sub * 0.12)
    elif sub >= 5000:
        return round_half_up(sub * 0.05)
    return 0


def coupon_value(order):
    if order.coupon is None:
        return 0
    val = COUPONS[order.coupon]
    sub = subtotal(order)
    disc = discount(order)
    max_val = sub - disc
    if val > max_val:
        return max_val
    return val


def total(order):
    sub = subtotal(order)
    disc = discount(order)
    coup = coupon_value(order)
    return sub - disc - coup


def round_half_up(n):
    return int(math.floor(n + 0.5))
