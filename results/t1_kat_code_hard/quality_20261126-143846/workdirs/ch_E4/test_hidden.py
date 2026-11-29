from market.models import Order
from market.pricing import subtotal, tax, total, TAX_RATES
from market.receipt import render
assert TAX_RATES == {'toys': 22, 'food': 4, 'tools': 5}
o = Order('ann')
o.add('A65', 3565, 2, 'toys')
o.add('A89', 2249, 2, 'food')
o.add('A50', 2129, 1, 'tools')
o.add('A49', 1661, 5, 'toys')
assert subtotal(o) == 22062 and tax(o) == 3682 and total(o) == 25744, (subtotal(o), tax(o), total(o))
r = render(o).splitlines()
assert len(r) == 7, r
assert r[-3:] == ['SUBTOTAL                     22062', 'TAX                           3682', 'TOTAL                        25744'], r[-3:]
try:
    Order('x').add('Z', 100, 1, 'unknown')
except ValueError:
    pass
else:
    raise AssertionError('no ValueError')
print('OK')
