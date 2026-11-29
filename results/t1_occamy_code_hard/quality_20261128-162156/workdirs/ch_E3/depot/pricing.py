import math

COUPONS = {'VIP': 150, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 20000:
        rate = 0.10
    elif sub >= 3000:
        rate = 0.05
    else:
        return 0
    raw = sub * rate
    rounded = math.floor(raw + 0.5)
    return rounded


def coupon_value(order):
    sub = subtotal(order)
    disc = discount(order)
    max_coupon = sub - disc
    if order.coupon is None:
        return 0
    return min(COUPONS[order.coupon], max_coupon)


def total(order):
    sub = subtotal(order)
    disc = discount(order)
    coup = coupon_value(order)
    return sub - disc - coup
