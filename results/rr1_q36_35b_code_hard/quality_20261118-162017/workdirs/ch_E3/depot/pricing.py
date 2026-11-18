import math

COUPONS = {'VIP': 150, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 20000:
        return round(sub * 0.10)
    elif sub >= 3000:
        return round(sub * 0.05)
    return 0


def coupon_value(order):
    sub = subtotal(order)
    disc = discount(order)
    max_coupon = COUPONS.get(order.coupon, 0) if order.coupon else 0
    available = sub - disc
    return min(max_coupon, available)


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
