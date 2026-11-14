from solution import semver_cmp as c
assert c('1.10.0', '1.9.3') == 1 and c('1.2.3', '1.2.3') == 0 and c('0.9.9', '1.0.0') == -1
assert c('2.0.10', '2.0.9') == 1
print('OK')
