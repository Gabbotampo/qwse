import math

COUPONS = {'FRIEND': 300, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 15000:
        return _round_half_up(sub * 0.12)
    if sub >= 5000:
        return _round_half_up(sub * 0.05)
    return 0


def _round_half_up(x):
    return int(math.floor(x + 0.5))


def coupon_value(order):
    sub = subtotal(order)
    disc = discount(order)
    max_coupon = sub - disc
    if order.coupon is None:
        return 0
    return min(COUPONS[order.coupon], max_coupon)


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
