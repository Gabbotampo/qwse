from decimal import Decimal, ROUND_HALF_UP

COUPONS = {'FRIEND': 300, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    s = subtotal(order)
    if s >= 15000:
        rate = Decimal('0.12')
    elif s >= 5000:
        rate = Decimal('0.05')
    else:
        return 0
    return int((Decimal(s) * rate).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def coupon_value(order):
    if not order.coupon:
        return 0
    try:
        cents = COUPONS[order.coupon]
    except KeyError:
        raise ValueError("unknown coupon") from None
    return min(cents, subtotal(order) - discount(order))


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
