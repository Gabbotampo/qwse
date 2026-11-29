from solution import parse, dump
TEXT = 'size -> `#tag\nname -> a``b\ntags -> red\nowner -> ?off\ncount -> x,y\n---\nnote -> `?maybe\n---\ntags -> `@home\nactive -> `@home\ncount -> line1`nline2\n---\nowner -> a``b\nname -> @line1`nline2,x`,y,plain text\ntags -> @x`,y\npath -> end,\nactive -> `#tag\n---\ntags -> #-451\nsize -> x,y\nnote -> ``start'
RECS = [{'size': '#tag', 'name': 'a`b', 'tags': 'red', 'owner': False, 'count': 'x,y'}, {'note': '?maybe'}, {'tags': '@home', 'active': '@home', 'count': 'line1\nline2'}, {'owner': 'a`b', 'name': ['line1\nline2', 'x,y', 'plain text'], 'tags': ['x,y'], 'path': 'end,', 'active': '#tag'}, {'tags': -451, 'size': 'x,y', 'note': '`start'}]
assert parse(TEXT) == RECS, parse(TEXT)
assert dump(RECS) == TEXT, dump(RECS)
for recs in [[{'count': False, 'path': True, 'tags': ['?maybe', '#tag'], 'size': -490}, {'path': -234, 'tags': ['plain text', 'end,', '`start']}], [{'size': ['x,y', 'a`b']}, {'count': 'end,', 'owner': []}, {'name': ['a`b', 'a`b']}], [{'path': []}], [{'size': 'end,', 'owner': ['#tag'], 'count': True, 'tags': 'plain text'}, {'size': '@home', 'tags': 'red', 'active': 'plain text'}], [{'active': ['x,y', 'a`b', 'end,']}, {'active': 126, 'note': 'end,', 'size': 'end,'}], [{'path': False}, {'size': [], 'tags': ['`start', 'a`b'], 'path': True, 'count': 'x,y'}, {'active': 92, 'path': -123, 'size': 'a`b'}]]:
    assert parse(dump(recs)) == recs, recs
CANON = ['count -> ?off\npath -> ?on\ntags -> @?maybe,#tag\nsize -> #-490\n---\npath -> #-234\ntags -> @plain text,end`,,``start', 'size -> @x`,y,a``b\n---\ncount -> end,\nowner -> @\n---\nname -> @a``b,a``b', 'path -> @', 'size -> end,\nowner -> @#tag\ncount -> ?on\ntags -> plain text\n---\nsize -> `@home\ntags -> red\nactive -> plain text', 'active -> @x`,y,a``b,end`,\n---\nactive -> #126\nnote -> end,\nsize -> end,', 'path -> ?off\n---\nsize -> @\ntags -> @``start,a``b\npath -> ?on\ncount -> x,y\n---\nactive -> #92\npath -> #-123\nsize -> a``b']
MORE = [[{'count': False, 'path': True, 'tags': ['?maybe', '#tag'], 'size': -490}, {'path': -234, 'tags': ['plain text', 'end,', '`start']}], [{'size': ['x,y', 'a`b']}, {'count': 'end,', 'owner': []}, {'name': ['a`b', 'a`b']}], [{'path': []}], [{'size': 'end,', 'owner': ['#tag'], 'count': True, 'tags': 'plain text'}, {'size': '@home', 'tags': 'red', 'active': 'plain text'}], [{'active': ['x,y', 'a`b', 'end,']}, {'active': 126, 'note': 'end,', 'size': 'end,'}], [{'path': False}, {'size': [], 'tags': ['`start', 'a`b'], 'path': True, 'count': 'x,y'}, {'active': 92, 'path': -123, 'size': 'a`b'}]]
for t, r in zip(CANON, MORE):
    assert dump(r) == t, (dump(r), t)
    assert parse(t) == r
assert parse('') == [] and dump([]) == ''
for bad in ['nameoops', 'n -> #1x', 'n -> ?maybe', 'n -> a`q']:
    try:
        parse(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(('no ValueError', bad))
print('OK')
