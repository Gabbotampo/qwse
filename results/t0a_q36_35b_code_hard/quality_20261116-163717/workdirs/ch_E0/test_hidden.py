from depot.models import Order
from depot.pricing import subtotal, tax, total, TAX_RATES
from depot.receipt import render
assert TAX_RATES == {'tools': 22, 'food': 22, 'books': 10}
o = Order('ann')
o.add('A29', 2654, 3, 'tools')
o.add('A90', 1808, 3, 'food')
o.add('A78', 4918, 2, 'books')
o.add('A80', 3509, 2, 'tools')
assert subtotal(o) == 30240 and tax(o) == 5473 and total(o) == 35713, (subtotal(o), tax(o), total(o))
r = render(o).splitlines()
assert len(r) == 7, r
assert r[-3:] == ['SUBTOTAL                     30240', 'TAX                           5473', 'TOTAL                        35713'], r[-3:]
try:
    Order('x').add('Z', 100, 1, 'unknown')
except ValueError:
    pass
else:
    raise AssertionError('no ValueError')
print('OK')
