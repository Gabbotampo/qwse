TAX_RATES = {'toys': 22, 'food': 4, 'tools': 5}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    import math
    return sum(
        math.floor(line_total(l) * rate / 100 + 0.5)
        for l in order.lines
        for rate in [TAX_RATES[l.category]]
    )


def total(order):
    return subtotal(order) + tax(order)
