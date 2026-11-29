from decimal import ROUND_HALF_UP, Decimal

COUPONS = {'FRIEND': 300, 'WELCOME': 300}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def discount(order):
    sub = subtotal(order)
    if sub >= 15000:
        rate = Decimal(12) / Decimal(100)
    elif sub >= 5000:
        rate = Decimal(5) / Decimal(100)
    else:
        return 0
    return int((Decimal(sub) * rate).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def coupon_value(order):
    return min(discount(order) and subtotal(order) - discount(order), COUPONS.get(order.coupon or "", 0))


def total(order):
    return subtotal(order) - discount(order) - coupon_value(order)
