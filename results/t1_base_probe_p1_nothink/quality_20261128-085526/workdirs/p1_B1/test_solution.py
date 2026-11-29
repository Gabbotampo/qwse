from solution import parse, dump
TEXT = 'active=#340\ntags=^?maybe\nowner=^@home\n~~\nnote=^?maybe\n~~\nnote=?on\nowner=#416\nsize=\nname=#192'
RECS = [{'active': 340, 'tags': '?maybe', 'owner': '@home'}, {'note': '?maybe'}, {'note': True, 'owner': 416, 'size': '', 'name': 192}]
assert parse(TEXT) == RECS, parse(TEXT)
assert dump(RECS) == TEXT, dump(RECS)
for recs in [[{'tags': '?maybe', 'size': '^start'}], [{'note': 'x|y', 'tags': 'end|', 'size': 395, 'count': '^start'}, {'note': ['@home', 'end|']}], [{'size': 288, 'owner': 'line1\nline2', 'path': 482, 'name': 'x|y'}, {'note': 'line1\nline2'}], [{'note': False, 'name': 61, 'active': []}, {'name': 'x|y', 'path': [], 'active': -328, 'owner': ['x|y', 'end|', 'plain text']}], [{'count': '^start', 'tags': 'end|', 'path': ['^start'], 'active': '?maybe'}], [{'size': 'a^b', 'tags': ''}, {'tags': 'x|y'}, {'note': 'a^b', 'size': 'x|y', 'active': 24}]]:
    assert parse(dump(recs)) == recs, recs
CANON = ['tags=^?maybe\nsize=^^start', 'note=x|y\ntags=end|\nsize=#395\ncount=^^start\n~~\nnote=@@home|end^|', 'size=#288\nowner=line1^nline2\npath=#482\nname=x|y\n~~\nnote=line1^nline2', 'note=?off\nname=#61\nactive=@\n~~\nname=x|y\npath=@\nactive=#-328\nowner=@x^|y|end^||plain text', 'count=^^start\ntags=end|\npath=@^^start\nactive=^?maybe', 'size=a^^b\ntags=\n~~\ntags=x|y\n~~\nnote=a^^b\nsize=x|y\nactive=#24']
MORE = [[{'tags': '?maybe', 'size': '^start'}], [{'note': 'x|y', 'tags': 'end|', 'size': 395, 'count': '^start'}, {'note': ['@home', 'end|']}], [{'size': 288, 'owner': 'line1\nline2', 'path': 482, 'name': 'x|y'}, {'note': 'line1\nline2'}], [{'note': False, 'name': 61, 'active': []}, {'name': 'x|y', 'path': [], 'active': -328, 'owner': ['x|y', 'end|', 'plain text']}], [{'count': '^start', 'tags': 'end|', 'path': ['^start'], 'active': '?maybe'}], [{'size': 'a^b', 'tags': ''}, {'tags': 'x|y'}, {'note': 'a^b', 'size': 'x|y', 'active': 24}]]
for t, r in zip(CANON, MORE):
    assert dump(r) == t, (dump(r), t)
    assert parse(t) == r
assert parse('') == [] and dump([]) == ''
for bad in ['nameoops', 'n=#1x', 'n=?maybe', 'n=a^q']:
    try:
        parse(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(('no ValueError', bad))
print('OK')
