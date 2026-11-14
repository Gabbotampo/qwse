from shop.cart import Cart
from shop.receipt import render
c = Cart()
c.add('apple', 0.35, 3)
c.add('pear', 1.10)
assert c.total_cents() == 215, c.total_cents()
assert all(isinstance(i.unit_price_cents, int) for i in c.items), [i.unit_price_cents for i in c.items]
assert render(c).splitlines() == ['apple x3 0.35', 'pear x1 1.10', 'TOTAL 2.15'], render(c)
print('OK')
