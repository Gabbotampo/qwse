"""Shipping fee for an order. See the pricing documentation."""


def shipping_fee_cents(total_cents, tier=None):
    if tier == 'onyx':
        return 0
    if total_cents < 4500:
        fee = 490
    elif total_cents < 15000:
        fee = 250
    else:
        fee = 0
    if tier == 'amber':
        fee = fee // 2
    return fee
