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
    return int((Decimal(sub) * rate).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def coupon_value(order):
    if order.coupon is None:
        return 0
    cents = COUPONS.get(order.coupon, 0)
    if cents <= 0:
        return 0
    remaining = subtotal(order) - discount(order)
    return min(cents, max(0, remaining))


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
