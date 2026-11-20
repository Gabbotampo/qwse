from solution import rle_encode, rle_decode
assert rle_encode('aaabcc') == 'a3b1c2'
assert rle_encode('你你好') == '你2好1'
assert rle_encode('x' * 12) == 'x12'
assert rle_encode('') == ''
assert rle_decode('a3b1c2') == 'aaabcc'
assert rle_decode('x12y1') == 'x' * 12 + 'y'
assert rle_decode('') == ''
for s in ['ab', 'zzzzzzzzzzzzzzzzzzzzq', '中中中文']:
    assert rle_decode(rle_encode(s)) == s, s
print('OK')
