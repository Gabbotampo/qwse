from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {'toys': 22, 'food': 4, 'tools': 5}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    total = 0
    for l in order.lines:
        rate = TAX_RATES.get(l.category)
        if rate is None:
            raise ValueError(f"no tax rate for category {l.category!r}")
        line_tax = Decimal(line_total(l)) * Decimal(rate) / Decimal(100)
        total += int(line_tax.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    return total


def total(order):
    return subtotal(order) + tax(order)
