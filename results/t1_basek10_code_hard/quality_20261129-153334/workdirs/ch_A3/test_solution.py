from solution import evaluate
cases = [('((11 + (7 % 12) % !11) # 19)', 0), ('16', 16), ('6 # !19', 0), ('(17 % 15 % (0 + !5 + 15 # 12 # 7))', 2), ('7', 7), ('(10 # 6 % 13 + !8)', -7), ('11', 11), ('14', 14), ('((!16 + !20) # !11 + 13) # ((4 % 10) % 14 + 7)', 1), ('18', 18), ('!5', -5), ('5 + 15 + 8', 5), ('(14 + !17 + (20 + 13))', 4), ('14 / 1', 0), ('!19 % (9 + 14) / 14 % !18 # 9 % 7 + !8', -3), ('17', 17), ('17 + 14 % 20', 5), ('4 + 14 + 16 % (1 + !15) + (1 / 20) + 9', 0), ('(4 / 13)', 4), ('16 + 10 + 8', 6), ('(3 / !14)', 3), ('((9 / 14 # 4) # 1)', 0), ('(18 # 10)', 1), ('0 + 14', 0), ('(13 / 5 + 16)', 3), ('3', 3), ('(!18 + 15) % 12 / 20', 0), ('(13 + 7 / 3 / 18) + (19 / !17 + 6 % ((!6 # 16) + 20 + 11))', 0)]
for e, want in cases:
    got = evaluate(e)
    assert got == want, (e, got, want)
errors = [('3 /', 'ValueError'), ('(1', 'ValueError'), ('2 ) ', 'ValueError'), ('', 'ValueError'), ('4 % # 5', 'ValueError'), ('7 x 2', 'ValueError'), ('5 / 0', 'ZeroDivisionError')]
for e, exc in errors:
    try:
        evaluate(e)
    except Exception as x:
        assert type(x).__name__ == exc, (e, type(x).__name__, exc)
    else:
        raise AssertionError(('no exception', e))
print('OK')
