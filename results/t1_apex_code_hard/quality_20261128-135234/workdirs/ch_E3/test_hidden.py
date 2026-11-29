from depot.models import Order
from depot.pricing import subtotal, discount, coupon_value, total, COUPONS
from depot.receipt import render
assert COUPONS == {'VIP': 150, 'WELCOME': 300}
o = Order('bo')
o.add('A67', 2769, 4, 'books')
o.add('A70', 4458, 3, 'tools')
o.add('A38', 3904, 1, 'garden')
o.add('A17', 4133, 2, 'books')
assert discount(o) == 3662 and coupon_value(o) == 0 and total(o) == 32958
o.apply_coupon('VIP')
assert coupon_value(o) == 150 and total(o) == 32808
assert render(o).splitlines()[-4:] == ['SUBTOTAL                     36620', 'DISCOUNT                     -3662', 'COUPON                        -150', 'TOTAL                        32808'], render(o)
z = Order('z')
z.add('X', 100, 1, 'any')
z.apply_coupon('VIP')
assert discount(z) == 0 and coupon_value(z) == 100 and total(z) == 0
assert render(z).splitlines()[-1] == 'TOTAL                            0'
try:
    z.apply_coupon('NOPE')
except ValueError:
    pass
else:
    raise AssertionError('no ValueError')
print('OK')
