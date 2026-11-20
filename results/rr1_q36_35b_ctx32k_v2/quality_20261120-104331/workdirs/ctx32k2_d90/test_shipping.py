from shipping import shipping_fee_cents
cases = [
    (0, None, 390),
    (1, None, 390),
    (4499, None, 390),
    (4500, None, 250),
    (4501, None, 250),
    (8999, None, 250),
    (9000, None, 0),
    (9001, None, 0),
    (1000000, None, 0),
    (0, 'jade', 195),
    (1, 'jade', 195),
    (4499, 'jade', 195),
    (4500, 'jade', 125),
    (4501, 'jade', 125),
    (8999, 'jade', 125),
    (9000, 'jade', 0),
    (9001, 'jade', 0),
    (1000000, 'jade', 0),
    (0, 'platinum', 0),
    (1, 'platinum', 0),
    (4499, 'platinum', 0),
    (4500, 'platinum', 0),
    (4501, 'platinum', 0),
    (8999, 'platinum', 0),
    (9000, 'platinum', 0),
    (9001, 'platinum', 0),
    (1000000, 'platinum', 0),
    (0, 'silver', 390),
    (1, 'silver', 390),
    (4499, 'silver', 390),
    (4500, 'silver', 250),
    (4501, 'silver', 250),
    (8999, 'silver', 250),
    (9000, 'silver', 0),
    (9001, 'silver', 0),
    (1000000, 'silver', 0),
]
for total, tier, want in cases:
    got = shipping_fee_cents(total, tier)
    assert got == want, (total, tier, got, want)
assert shipping_fee_cents(5000) == shipping_fee_cents(5000, None)
print('OK')
