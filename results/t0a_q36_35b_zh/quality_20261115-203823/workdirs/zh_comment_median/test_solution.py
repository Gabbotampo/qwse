from solution import median
src = [5, 1, 4]
assert median(src) == 4, median(src)
assert src == [5, 1, 4], 'input modified'
assert median([7, 1, 3, 9]) == 5
assert median([2]) == 2
assert median([1.5, 0.5]) == 1.0
try:
    median([])
    raise SystemExit('no ValueError')
except ValueError:
    pass
print('OK')
