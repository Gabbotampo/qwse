from solution import flatten
src = [1, [2, [3, [4]], 5], [], 'ab', (6, 7), {'k': 1}]
assert flatten(src) == [1, 2, 3, 4, 5, 'ab', (6, 7), {'k': 1}]
assert src[1] == [2, [3, [4]], 5], 'input modified'
assert flatten([]) == []
deep = x = []
for i in range(3000):
    y = [i]
    x.append(y)
    x = y
assert flatten(deep) == list(range(3000))
print('OK')
