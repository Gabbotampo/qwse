from solution import parse, dump
TEXT = 'name=\\@home\nactive=\n%%\ncount=\\\\start\nactive=\nowner=#130\nsize=\n%%\nowner=#-201\nsize=#-242\nactive=@@home;a\\\\b\npath=@#tag\nnote=@@home;a\\\\b;line1\\nline2\n%%\nactive=#-210\ncount=line1\\nline2'
RECS = [{'name': '@home', 'active': ''}, {'count': '\\start', 'active': '', 'owner': 130, 'size': ''}, {'owner': -201, 'size': -242, 'active': ['@home', 'a\\b'], 'path': ['#tag'], 'note': ['@home', 'a\\b', 'line1\nline2']}, {'active': -210, 'count': 'line1\nline2'}]
assert parse(TEXT) == RECS, parse(TEXT)
assert dump(RECS) == TEXT, dump(RECS)
for recs in [[{'owner': 'line1\nline2', 'active': ['#tag', 'plain text', 'x;y'], 'count': '?maybe'}, {'active': '?maybe', 'count': -46, 'tags': '?maybe'}, {'active': [], 'note': ''}], [{'tags': True, 'active': True, 'size': ['#tag'], 'note': []}], [{'owner': 'line1\nline2', 'active': 124}, {'active': 'a\\b'}], [{'tags': ['@home'], 'note': [], 'owner': ['line1\nline2', 'red', 'plain text'], 'name': ''}], [{'note': True, 'owner': 'plain text'}, {'note': '#tag'}, {'count': ['a\\b', 'plain text', 'line1\nline2']}], [{'owner': 367, 'note': -132, 'path': ['line1\nline2', '@home', '@home'], 'tags': -41}]]:
    assert parse(dump(recs)) == recs, recs
CANON = ['owner=line1\\nline2\nactive=@#tag;plain text;x\\;y\ncount=\\?maybe\n%%\nactive=\\?maybe\ncount=#-46\ntags=\\?maybe\n%%\nactive=@\nnote=', 'tags=?true\nactive=?true\nsize=@#tag\nnote=@', 'owner=line1\\nline2\nactive=#124\n%%\nactive=a\\\\b', 'tags=@@home\nnote=@\nowner=@line1\\nline2;red;plain text\nname=', 'note=?true\nowner=plain text\n%%\nnote=\\#tag\n%%\ncount=@a\\\\b;plain text;line1\\nline2', 'owner=#367\nnote=#-132\npath=@line1\\nline2;@home;@home\ntags=#-41']
MORE = [[{'owner': 'line1\nline2', 'active': ['#tag', 'plain text', 'x;y'], 'count': '?maybe'}, {'active': '?maybe', 'count': -46, 'tags': '?maybe'}, {'active': [], 'note': ''}], [{'tags': True, 'active': True, 'size': ['#tag'], 'note': []}], [{'owner': 'line1\nline2', 'active': 124}, {'active': 'a\\b'}], [{'tags': ['@home'], 'note': [], 'owner': ['line1\nline2', 'red', 'plain text'], 'name': ''}], [{'note': True, 'owner': 'plain text'}, {'note': '#tag'}, {'count': ['a\\b', 'plain text', 'line1\nline2']}], [{'owner': 367, 'note': -132, 'path': ['line1\nline2', '@home', '@home'], 'tags': -41}]]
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
