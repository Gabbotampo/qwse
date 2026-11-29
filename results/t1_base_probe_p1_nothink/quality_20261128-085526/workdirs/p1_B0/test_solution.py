from solution import parse, dump
TEXT = 'name=end|\nnote=@x\\|y|line1\\nline2\nowner=?on\ntags=?on\npath=@@home\n~~\ncount=#-212\n~~\nnote=?off\nowner=@#tag|?maybe\nactive=?on\nsize=#-318\ncount=\n~~\nactive=plain text\ntags=\\?maybe\nname=@@home|line1\\nline2|end\\|\ncount=@\nowner=red'
RECS = [{'name': 'end|', 'note': ['x|y', 'line1\nline2'], 'owner': True, 'tags': True, 'path': ['@home']}, {'count': -212}, {'note': False, 'owner': ['#tag', '?maybe'], 'active': True, 'size': -318, 'count': ''}, {'active': 'plain text', 'tags': '?maybe', 'name': ['@home', 'line1\nline2', 'end|'], 'count': [], 'owner': 'red'}]
assert parse(TEXT) == RECS, parse(TEXT)
assert dump(RECS) == TEXT, dump(RECS)
for recs in [[{'owner': ['a\\b', 'line1\nline2', '\\start']}], [{'name': 'line1\nline2', 'note': True, 'owner': 201}, {'tags': 'line1\nline2', 'active': 'a\\b', 'size': 'line1\nline2'}], [{'owner': '\\start', 'count': True}], [{'name': ['red']}, {'count': ['?maybe'], 'tags': 186, 'path': ['plain text', 'end|'], 'name': 'end|'}, {'active': False, 'note': '\\start', 'tags': 451, 'path': -416}], [{'tags': -49, 'owner': '#tag'}, {'size': '@home', 'note': False}, {'path': 258}], [{'count': [], 'tags': True}, {'path': -106}]]:
    assert parse(dump(recs)) == recs, recs
CANON = ['owner=@a\\\\b|line1\\nline2|\\\\start', 'name=line1\\nline2\nnote=?on\nowner=#201\n~~\ntags=line1\\nline2\nactive=a\\\\b\nsize=line1\\nline2', 'owner=\\\\start\ncount=?on', 'name=@red\n~~\ncount=@?maybe\ntags=#186\npath=@plain text|end\\|\nname=end|\n~~\nactive=?off\nnote=\\\\start\ntags=#451\npath=#-416', 'tags=#-49\nowner=\\#tag\n~~\nsize=\\@home\nnote=?off\n~~\npath=#258', 'count=@\ntags=?on\n~~\npath=#-106']
MORE = [[{'owner': ['a\\b', 'line1\nline2', '\\start']}], [{'name': 'line1\nline2', 'note': True, 'owner': 201}, {'tags': 'line1\nline2', 'active': 'a\\b', 'size': 'line1\nline2'}], [{'owner': '\\start', 'count': True}], [{'name': ['red']}, {'count': ['?maybe'], 'tags': 186, 'path': ['plain text', 'end|'], 'name': 'end|'}, {'active': False, 'note': '\\start', 'tags': 451, 'path': -416}], [{'tags': -49, 'owner': '#tag'}, {'size': '@home', 'note': False}, {'path': 258}], [{'count': [], 'tags': True}, {'path': -106}]]
for t, r in zip(CANON, MORE):
    assert dump(r) == t, (dump(r), t)
    assert parse(t) == r
assert parse('') == [] and dump([]) == ''
for bad in ['nameoops', 'n=#1x', 'n=?maybe', 'n=a\\q']:
    try:
        parse(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(('no ValueError', bad))
print('OK')
