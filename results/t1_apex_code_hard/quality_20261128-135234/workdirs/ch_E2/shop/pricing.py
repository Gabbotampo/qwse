from shop.models import Order


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax_line(line):
    rate = TAX_RATES[line.category]
    return round(line_total(line) * rate / 100, 0)


def tax(order):
    return sum(tax_line(l) for l in order.lines)


def total(order):
    return subtotal(order) + tax(order)
