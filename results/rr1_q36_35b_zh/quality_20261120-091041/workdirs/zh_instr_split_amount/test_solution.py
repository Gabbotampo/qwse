from solution import split_amount
assert split_amount(1000, 3) == [334, 333, 333]
assert split_amount(10, 4) == [3, 3, 2, 2]
assert split_amount(0, 2) == [0, 0]
assert split_amount(5, 1) == [5]
assert sum(split_amount(99991, 7)) == 99991
for bad in [(10, 0), (-1, 2)]:
    try:
        split_amount(*bad)
        raise SystemExit(f'no ValueError for {bad}')
    except ValueError:
        pass
print('OK')
