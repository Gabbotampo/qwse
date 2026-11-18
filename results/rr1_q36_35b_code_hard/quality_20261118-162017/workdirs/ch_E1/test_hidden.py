from shop.models import Order
from shop.pricing import subtotal, discount, coupon_value, total, COUPONS
from shop.receipt import render
assert COUPONS == {'FRIEND': 300, 'WELCOME': 300}
o = Order('bo')
o.add('A26', 2211, 5, 'tools')
o.add('A26', 986, 5, 'toys')
o.add('A74', 149, 1, 'garden')
o.add('A81', 352, 4, 'tools')
assert discount(o) == 2105 and coupon_value(o) == 0 and total(o) == 15437
o.apply_coupon('FRIEND')
assert coupon_value(o) == 300 and total(o) == 15137
assert render(o).splitlines()[-4:] == ['SUBTOTAL                     17542', 'DISCOUNT                     -2105', 'COUPON                        -300', 'TOTAL                        15137'], render(o)
z = Order('z')
z.add('X', 100, 1, 'any')
z.apply_coupon('FRIEND')
assert discount(z) == 0 and coupon_value(z) == 100 and total(z) == 0
assert render(z).splitlines()[-1] == 'TOTAL                            0'
try:
    z.apply_coupon('NOPE')
except ValueError:
    pass
else:
    raise AssertionError('no ValueError')
print('OK')
