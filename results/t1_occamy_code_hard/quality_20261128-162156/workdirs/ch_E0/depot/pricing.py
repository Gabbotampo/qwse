from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {'tools': 22, 'food': 22, 'books': 10}


def line_total(line):
    return line.unit_cents * line.qty


def line_tax(line):
    total = line_total(line)
    rate = Decimal(TAX_RATES[line.category])
    tax = (Decimal(total) * rate / Decimal(100)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    return int(tax)


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    return sum(line_tax(l) for l in order.lines)


def total(order):
    return subtotal(order) + tax(order)
