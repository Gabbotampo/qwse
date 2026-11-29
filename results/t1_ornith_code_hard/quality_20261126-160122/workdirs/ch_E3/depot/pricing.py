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
    return int(math.floor(sub * rate + 0.5))


def coupon_value(order):
    return min(COUPONS[order.coupon], subtotal(order) - discount(order)) if order.coupon else 0


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
