from solution import Frac
assert Frac(2, -4) == Frac(-1, 2) and repr(Frac(2, -4)) == '-1/2'
assert repr(Frac(6, 3)) == '2' and repr(Frac(0, 5)) == '0' and repr(Frac(-3, -9)) == '1/3'
assert Frac(1, 2) + Frac(1, 3) == Frac(5, 6)
assert Frac(1, 2) - Frac(1, 3) == Frac(1, 6)
assert Frac(1, 2) * Frac(2, 3) == Frac(1, 3)
assert Frac(1, 2) / Frac(1, 4) == Frac(2, 1)
assert Frac(1, 3) < Frac(1, 2) and not (Frac(1, 2) < Frac(2, 4))
assert sorted([Frac(1, 2), Frac(-1, 3), Frac(2, 5)]) == [Frac(-1, 3), Frac(2, 5), Frac(1, 2)]
try:
    Frac(1, 0)
except ZeroDivisionError:
    pass
else:
    raise AssertionError('no ZeroDivisionError')
print('OK')
