from solution import parse, dump
TEXT = 'note -> x,y\nname -> @x\\,y,end\\,,end\\,\n%%\nsize -> @\n%%\ntags -> \\?maybe'
RECS = [{'note': 'x,y', 'name': ['x,y', 'end,', 'end,']}, {'size': []}, {'tags': '?maybe'}]
assert parse(TEXT) == RECS, parse(TEXT)
assert dump(RECS) == TEXT, dump(RECS)
for recs in [[{'owner': ['?maybe'], 'size': 'plain text', 'name': 'plain text'}, {'tags': ['x,y', 'end,', '#tag'], 'size': 'plain text', 'count': 309}, {'active': 112, 'owner': False, 'note': 'end,', 'tags': ['red']}], [{'owner': -479, 'tags': [], 'active': False, 'size': []}], [{'active': 'a\\b', 'owner': 320, 'name': 465, 'count': '#tag'}, {'path': 'line1\nline2'}, {'owner': True, 'name': True}], [{'note': -61, 'count': 'end,', 'size': False}, {'owner': 'plain text', 'note': 'line1\nline2'}], [{'tags': '', 'count': True, 'active': []}, {'active': ['x,y', '#tag'], 'name': 'plain text', 'path': ['x,y', '?maybe', 'end,'], 'size': '@home'}, {'size': 'a\\b', 'active': 'x,y', 'name': False}], [{'path': False, 'owner': -236}, {'path': False, 'name': True, 'note': 'end,', 'owner': '@home'}, {'path': True, 'note': []}]]:
    assert parse(dump(recs)) == recs, recs
CANON = ['owner -> @?maybe\nsize -> plain text\nname -> plain text\n%%\ntags -> @x\\,y,end\\,,#tag\nsize -> plain text\ncount -> #309\n%%\nactive -> #112\nowner -> ?off\nnote -> end,\ntags -> @red', 'owner -> #-479\ntags -> @\nactive -> ?off\nsize -> @', 'active -> a\\\\b\nowner -> #320\nname -> #465\ncount -> \\#tag\n%%\npath -> line1\\nline2\n%%\nowner -> ?on\nname -> ?on', 'note -> #-61\ncount -> end,\nsize -> ?off\n%%\nowner -> plain text\nnote -> line1\\nline2', 'tags -> \ncount -> ?on\nactive -> @\n%%\nactive -> @x\\,y,#tag\nname -> plain text\npath -> @x\\,y,?maybe,end\\,\nsize -> \\@home\n%%\nsize -> a\\\\b\nactive -> x,y\nname -> ?off', 'path -> ?off\nowner -> #-236\n%%\npath -> ?off\nname -> ?on\nnote -> end,\nowner -> \\@home\n%%\npath -> ?on\nnote -> @']
MORE = [[{'owner': ['?maybe'], 'size': 'plain text', 'name': 'plain text'}, {'tags': ['x,y', 'end,', '#tag'], 'size': 'plain text', 'count': 309}, {'active': 112, 'owner': False, 'note': 'end,', 'tags': ['red']}], [{'owner': -479, 'tags': [], 'active': False, 'size': []}], [{'active': 'a\\b', 'owner': 320, 'name': 465, 'count': '#tag'}, {'path': 'line1\nline2'}, {'owner': True, 'name': True}], [{'note': -61, 'count': 'end,', 'size': False}, {'owner': 'plain text', 'note': 'line1\nline2'}], [{'tags': '', 'count': True, 'active': []}, {'active': ['x,y', '#tag'], 'name': 'plain text', 'path': ['x,y', '?maybe', 'end,'], 'size': '@home'}, {'size': 'a\\b', 'active': 'x,y', 'name': False}], [{'path': False, 'owner': -236}, {'path': False, 'name': True, 'note': 'end,', 'owner': '@home'}, {'path': True, 'note': []}]]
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
