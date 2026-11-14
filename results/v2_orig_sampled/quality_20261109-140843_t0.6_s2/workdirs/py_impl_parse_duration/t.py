from solution import parse_duration as p
assert p('1h30m') == 5400 and p('45s') == 45 and p('2d') == 172800 and p('1h0m5s') == 3605
for bad in ['', '5', '1m1h', '1x', 'h', '1h1h']:
    try:
        p(bad)
    except ValueError:
        continue
    raise AssertionError(bad)
print('OK')
