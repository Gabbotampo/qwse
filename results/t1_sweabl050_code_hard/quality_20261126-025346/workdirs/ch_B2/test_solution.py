from solution import parse, dump
TEXT = 'owner -> @a\\\\b\nnote -> red\ntags -> @\ncount -> \\#tag\nname -> @@home,plain text\n%%\nsize -> ?N\nnote -> ?N\ncount -> ?N\nname -> #-422\n%%\nnote -> #-242\nname -> #23\n%%\nactive -> \\@home\nname -> #-476\nsize -> \\#tag\ntags -> ?Y\npath -> @end\\,,?maybe'
RECS = [{'owner': ['a\\b'], 'note': 'red', 'tags': [], 'count': '#tag', 'name': ['@home', 'plain text']}, {'size': False, 'note': False, 'count': False, 'name': -422}, {'note': -242, 'name': 23}, {'active': '@home', 'name': -476, 'size': '#tag', 'tags': True, 'path': ['end,', '?maybe']}]
assert parse(TEXT) == RECS, parse(TEXT)
assert dump(RECS) == TEXT, dump(RECS)
for recs in [[{'note': False, 'size': ['red', 'plain text', 'plain text'], 'path': [], 'count': ['@home', '@home']}, {'name': False}], [{'owner': [], 'name': -251}, {'path': '', 'active': -290}], [{'path': False, 'name': 'plain text', 'note': [], 'count': 'end,'}, {'owner': '@home'}], [{'size': ['\\start', 'x,y', 'x,y']}], [{'note': 'a\\b'}, {'note': 'end,', 'active': 'plain text', 'owner': 'red'}, {'name': '\\start', 'path': 'red', 'size': ''}], [{'path': -80, 'size': False, 'owner': -326}]]:
    assert parse(dump(recs)) == recs, recs
CANON = ['note -> ?N\nsize -> @red,plain text,plain text\npath -> @\ncount -> @@home,@home\n%%\nname -> ?N', 'owner -> @\nname -> #-251\n%%\npath -> \nactive -> #-290', 'path -> ?N\nname -> plain text\nnote -> @\ncount -> end,\n%%\nowner -> \\@home', 'size -> @\\\\start,x\\,y,x\\,y', 'note -> a\\\\b\n%%\nnote -> end,\nactive -> plain text\nowner -> red\n%%\nname -> \\\\start\npath -> red\nsize -> ', 'path -> #-80\nsize -> ?N\nowner -> #-326']
MORE = [[{'note': False, 'size': ['red', 'plain text', 'plain text'], 'path': [], 'count': ['@home', '@home']}, {'name': False}], [{'owner': [], 'name': -251}, {'path': '', 'active': -290}], [{'path': False, 'name': 'plain text', 'note': [], 'count': 'end,'}, {'owner': '@home'}], [{'size': ['\\start', 'x,y', 'x,y']}], [{'note': 'a\\b'}, {'note': 'end,', 'active': 'plain text', 'owner': 'red'}, {'name': '\\start', 'path': 'red', 'size': ''}], [{'path': -80, 'size': False, 'owner': -326}]]
for t, r in zip(CANON, MORE):
    assert dump(r) == t, (dump(r), t)
    assert parse(t) == r
assert parse('') == [] and dump([]) == ''
for bad in ['nameoops', 'n -> #1x', 'n -> ?maybe', 'n -> a\\q']:
    try:
        parse(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(('no ValueError', bad))
print('OK')
