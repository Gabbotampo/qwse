from solution import paginate
xs = list(range(1, 11))
assert paginate(xs, 1, 3) == [1, 2, 3]
assert paginate(xs, 4, 3) == [10]
assert paginate(xs, 5, 3) == []
assert paginate(xs, 2, 5) == [6, 7, 8, 9, 10]
for bad in [(0, 3), (1, 0), (-1, 2)]:
    try:
        paginate(xs, *bad)
        raise SystemExit(f'no ValueError for {bad}')
    except ValueError:
        pass
print('OK')
