from decimal import Decimal, ROUND_HALF_UP

COUPONS = {'VIP': 150, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 20000:
        rate = Decimal('0.10')
    elif sub >= 3000:
        rate = Decimal('0.05')
    else:
        return 0
    disc = (sub * rate).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return int(disc)


def coupon_value(order):
    if order.coupon is None:
        return 0
    value = COUPONS[order.coupon]
    sub = subtotal(order)
    disc = discount(order)
    max_val = sub - disc
    return min(value, max(0, max_val))


def total(order):
    sub = subtotal(order)
    disc = discount(order)
    coup = coupon_value(order)
    return sub - disc - coup
