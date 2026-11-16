"""Shipping fee for an order. See the pricing documentation."""


def shipping_fee_cents(total_cents, tier=None):
    if tier == 'platinum':
        return 0
    if total_cents < 4500:
        fee = 390
    elif total_cents < 9000:
        fee = 250
    else:
        fee = 0
    if tier == 'jade':
        fee = fee // 2
    return fee
