import math

COUPONS = {'FRIEND': 300, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 15000:
        rate = 12
    elif sub >= 5000:
        rate = 5
    else:
        return 0
    # Round half up to the cent
    # discount_cents = sub * rate / 100
    # To round half up: floor(x + 0.5)
    discount_cents = math.floor(sub * rate / 100 + 0.5)
    return discount_cents


def coupon_value(order):
    if order.coupon is None:
        return 0
    val = COUPONS[order.coupon]
    sub = subtotal(order)
    disc = discount(order)
    max_val = sub - disc
    return min(val, max_val)


def total(order):
    sub = subtotal(order)
    disc = discount(order)
    coup = coupon_value(order)
    return sub - disc - coup
