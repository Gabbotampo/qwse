"""Shipping fee for an order. See the pricing documentation."""


def shipping_fee_cents(total_cents, tier=None):
    if tier == 'amber':
        return 0
    if total_cents < 3500:
        fee = 590
    elif total_cents < 9000:
        fee = 250
    else:
        fee = 0
    if tier == 'copper':
        fee = fee // 2
    return fee
