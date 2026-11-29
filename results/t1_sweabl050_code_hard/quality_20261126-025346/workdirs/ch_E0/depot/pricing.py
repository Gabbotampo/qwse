from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {'tools': 22, 'food': 22, 'books': 10}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    total_tax = 0
    for line in order.lines:
        rate = TAX_RATES.get(line.category)
        if rate is None:
            raise ValueError(f"no tax rate for category {line.category}")
        line_tax = Decimal(line_total(line)) * Decimal(rate) / Decimal(100)
        line_tax = line_tax.quantize(Decimal('1'), rounding=ROUND_HALF_UP)
        total_tax += line_tax
    return int(total_tax)


def total(order):
    return subtotal(order) + tax(order)
