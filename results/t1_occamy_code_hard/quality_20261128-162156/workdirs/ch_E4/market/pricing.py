TAX_RATES = {'toys': 22, 'food': 4, 'tools': 5}


def line_total(line):
    return line.unit_cents * line.qty


def line_tax(line):
    rate = TAX_RATES[line.category]
    raw = line_total(line) * rate / 100
    # Round half up to the nearest cent (integer).
    import math
    return math.floor(raw + 0.5)


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    return sum(line_tax(l) for l in order.lines)


def total(order):
    return subtotal(order) + tax(order)
