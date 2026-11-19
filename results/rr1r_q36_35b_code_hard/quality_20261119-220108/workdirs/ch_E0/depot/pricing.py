from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {'tools': 22, 'food': 22, 'books': 10}


def line_total(line):
    return line.unit_cents * line.qty


def line_tax(line):
    rate = TAX_RATES.get(line.category)
    if rate is None:
        raise ValueError(f"no tax rate for category {line.category}")
    # Calculate tax: (unit_cents * qty) * rate / 100
    # Use Decimal for precise rounding half up to the cent
    tax = Decimal(line.unit_cents * line.qty) * Decimal(rate) / Decimal(100)
    return int(tax.quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    return sum(line_tax(l) for l in order.lines)


def total(order):
    return subtotal(order) + tax(order)
