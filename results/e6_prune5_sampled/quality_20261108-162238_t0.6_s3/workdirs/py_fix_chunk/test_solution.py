from solution import chunk
assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]], chunk([1, 2, 3, 4, 5], 2)
assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]], 'second call differs'
assert chunk([], 3) == []
assert chunk([1, 2, 3], 3) == [[1, 2, 3]]
assert chunk([1, 2, 3], 5) == [[1, 2, 3]]
print('OK')
