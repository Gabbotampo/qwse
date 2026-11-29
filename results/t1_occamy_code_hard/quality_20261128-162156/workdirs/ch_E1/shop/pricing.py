from decimal import Decimal, ROUND_HALF_UP

COUPONS = {'FRIEND': 300, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 15000:
        rate = Decimal('0.12')
    elif sub >= 5000:
        rate = Decimal('0.05')
    else:
        return 0
    disc = (sub * rate).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    return int(disc)


def coupon_value(order):
    sub = subtotal(order)
    disc = discount(order)
    max_coupon = sub - disc
    if order.coupon is None:
        return 0
    value = COUPONS[order.coupon]
    return min(value, max(0, max_coupon))


def total(order):
    sub = subtotal(order)
    disc = discount(order)
    coup = coupon_value(order)
    return sub - disc - coup
