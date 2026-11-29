from solution import parse, dump
TEXT = 'path:#-264\ncount:red\n~~\nactive:?no\n~~\ntags:end,\nname:?yes\n~~\npath:line1\\nline2\nowner:?yes'
RECS = [{'path': -264, 'count': 'red'}, {'active': False}, {'tags': 'end,', 'name': True}, {'path': 'line1\nline2', 'owner': True}]
assert parse(TEXT) == RECS, parse(TEXT)
assert dump(RECS) == TEXT, dump(RECS)
for recs in [[{'tags': ''}, {'size': '\\start', 'tags': 'red'}, {'tags': 'plain text', 'owner': False, 'size': ''}], [{'size': True}, {'size': 'line1\nline2', 'active': True}, {'owner': False, 'count': 163}], [{'size': '?maybe', 'note': 'plain text', 'tags': 252, 'active': '@home'}, {'count': '#tag'}, {'count': ['@home'], 'path': ['?maybe'], 'note': 'end,', 'name': '@home'}], [{'count': -485}, {'name': True}], [{'tags': '\\start', 'name': ['@home'], 'active': '\\start'}, {'note': 'line1\nline2', 'size': -315, 'name': 'line1\nline2', 'tags': 'plain text'}], [{'size': [], 'count': 'end,', 'owner': 'red', 'tags': '?maybe'}]]:
    assert parse(dump(recs)) == recs, recs
CANON = ['tags:\n~~\nsize:\\\\start\ntags:red\n~~\ntags:plain text\nowner:?no\nsize:', 'size:?yes\n~~\nsize:line1\\nline2\nactive:?yes\n~~\nowner:?no\ncount:#163', 'size:\\?maybe\nnote:plain text\ntags:#252\nactive:\\@home\n~~\ncount:\\#tag\n~~\ncount:@@home\npath:@?maybe\nnote:end,\nname:\\@home', 'count:#-485\n~~\nname:?yes', 'tags:\\\\start\nname:@@home\nactive:\\\\start\n~~\nnote:line1\\nline2\nsize:#-315\nname:line1\\nline2\ntags:plain text', 'size:@\ncount:end,\nowner:red\ntags:\\?maybe']
MORE = [[{'tags': ''}, {'size': '\\start', 'tags': 'red'}, {'tags': 'plain text', 'owner': False, 'size': ''}], [{'size': True}, {'size': 'line1\nline2', 'active': True}, {'owner': False, 'count': 163}], [{'size': '?maybe', 'note': 'plain text', 'tags': 252, 'active': '@home'}, {'count': '#tag'}, {'count': ['@home'], 'path': ['?maybe'], 'note': 'end,', 'name': '@home'}], [{'count': -485}, {'name': True}], [{'tags': '\\start', 'name': ['@home'], 'active': '\\start'}, {'note': 'line1\nline2', 'size': -315, 'name': 'line1\nline2', 'tags': 'plain text'}], [{'size': [], 'count': 'end,', 'owner': 'red', 'tags': '?maybe'}]]
for t, r in zip(CANON, MORE):
    assert dump(r) == t, (dump(r), t)
    assert parse(t) == r
assert parse('') == [] and dump([]) == ''
for bad in ['nameoops', 'n:#1x', 'n:?maybe', 'n:a\\q']:
    try:
        parse(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(('no ValueError', bad))
print('OK')
