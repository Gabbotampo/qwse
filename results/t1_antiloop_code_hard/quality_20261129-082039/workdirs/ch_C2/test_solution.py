from solution import split_csv
assert split_csv('a,b,c') == ['a', 'b', 'c']
assert split_csv('"x,y",z') == ['x,y', 'z']
assert split_csv('"say ""hi""",2') == ['say "hi"', '2']
assert split_csv('') == ['']
assert split_csv('a,,b,') == ['a', '', 'b', '']
assert split_csv('a;"b;c"', sep=';') == ['a', 'b;c']
assert split_csv('ab"c,d') == ['ab"c', 'd']
try:
    split_csv('"open,x')
except ValueError:
    pass
else:
    raise AssertionError('no ValueError')
print('OK')
