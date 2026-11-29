from shop.models import Order
from shop.pricing import subtotal, tax, total, TAX_RATES
from shop.receipt import render
assert TAX_RATES == {'toys': 0, 'food': 4, 'books': 0}
o = Order('ann')
o.add('A60', 360, 2, 'toys')
o.add('A77', 1800, 4, 'food')
o.add('A21', 2953, 1, 'books')
o.add('A64', 3666, 2, 'toys')
assert subtotal(o) == 18205 and tax(o) == 288 and total(o) == 18493, (subtotal(o), tax(o), total(o))
r = render(o).splitlines()
assert len(r) == 7, r
assert r[-3:] == ['SUBTOTAL                     18205', 'TAX                            288', 'TOTAL                        18493'], r[-3:]
try:
    Order('x').add('Z', 100, 1, 'unknown')
except ValueError:
    pass
else:
    raise AssertionError('no ValueError')
print('OK')
