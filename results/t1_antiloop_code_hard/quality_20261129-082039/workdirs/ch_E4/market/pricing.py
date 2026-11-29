from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {'toys': 22, 'food': 4, 'tools': 5}


def line_total(line):
    return line.unit_cents * line.qty


def subtotal(order):
    return sum(line_total(l) for l in order.lines)


def tax(order):
    total_tax = 0
    for line in order.lines:
        rate = TAX_RATES.get(line.category)
        if rate is None:
            raise ValueError(f"no tax rate for category: {line.category}")
        # Calculate tax for this line: total * rate / 100, rounded half up to the cent
        line_tax = Decimal(line_total(line)) * Decimal(rate) / Decimal(100)
        # Round to nearest cent (integer cents) using ROUND_HALF_UP
        line_tax_rounded = line_tax.quantize(Decimal('1'), rounding=ROUND_HALF_UP)
        total_tax += int(line_tax_rounded)
    return total_tax


def total(order):
    return subtotal(order) + tax(order)
