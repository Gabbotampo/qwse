from solution import merge_intervals
src = [(8, 10), (1, 3), (2, 6), (15, 18), (18, 20)]
copy = list(src)
assert merge_intervals(src) == [(1, 6), (8, 10), (15, 20)], merge_intervals(src)
assert src == copy, 'input modified'
assert merge_intervals([]) == []
assert merge_intervals([(5, 5)]) == [(5, 5)]
assert merge_intervals([(1, 4), (2, 3)]) == [(1, 4)]
assert merge_intervals([(1, 3), (3, 5)]) == [(1, 5)]
assert merge_intervals([(-5, -1), (0, 2)]) == [(-5, -1), (0, 2)]
assert all(isinstance(t, tuple) for t in merge_intervals([(2, 3), (1, 2)]))
print('OK')
