from solution import LRU
c = LRU(2)
c.put('a', 1)
c.put('b', 2)
assert c.get('a') == 1
c.put('c', 3)
assert c.get('b') is None and c.keys() == ['a', 'c'], c.keys()
c.put('a', 10)
assert c.keys() == ['c', 'a'] and c.get('a') == 10
c.put('d', 4)
assert c.keys() == ['a', 'd'] and c.get('c', 'x') == 'x'
one = LRU(1)
one.put(1, 1)
one.put(1, 2)
assert one.get(1) == 2 and one.keys() == [1]
one.put(2, 3)
assert one.keys() == [2]
d = LRU(2)
d.put('a', 1)
d.put('b', 2)
d.put('b', 20)
assert d.keys() == ['a', 'b'] and d.get('a') == 1, d.keys()
try:
    LRU(0)
except ValueError:
    pass
else:
    raise AssertionError('no ValueError')
print('OK')
