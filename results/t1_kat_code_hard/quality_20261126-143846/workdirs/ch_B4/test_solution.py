from solution import parse, dump
TEXT = 'name -> ``start\nactive -> x|y\nowner -> #-58\n~~\nactive -> `?maybe\n~~\nsize -> ``start'
RECS = [{'name': '`start', 'active': 'x|y', 'owner': -58}, {'active': '?maybe'}, {'size': '`start'}]
assert parse(TEXT) == RECS, parse(TEXT)
assert dump(RECS) == TEXT, dump(RECS)
for recs in [[{'path': 'x|y', 'active': '@home', 'note': '', 'owner': 'a`b'}, {'note': 'a`b', 'count': 208, 'owner': 'plain text', 'name': '#tag'}], [{'path': False, 'count': True, 'tags': ['?maybe', 'plain text'], 'owner': -195}], [{'owner': False, 'name': True, 'count': 'plain text', 'note': ['end|', '#tag', 'plain text']}], [{'name': '@home'}, {'owner': 'x|y', 'count': ['`start', 'line1\nline2', '@home'], 'path': True, 'name': -316}], [{'path': ['#tag'], 'owner': -143, 'active': 'x|y', 'size': '?maybe'}, {'note': '#tag', 'owner': False, 'active': '`start'}, {'size': [], 'count': 'a`b', 'name': True}], [{'tags': False, 'note': ['#tag', 'red', '?maybe'], 'path': ['?maybe', 'end|']}]]:
    assert parse(dump(recs)) == recs, recs
CANON = ['path -> x|y\nactive -> `@home\nnote -> \nowner -> a``b\n~~\nnote -> a``b\ncount -> #208\nowner -> plain text\nname -> `#tag', 'path -> ?false\ncount -> ?true\ntags -> @?maybe|plain text\nowner -> #-195', 'owner -> ?false\nname -> ?true\ncount -> plain text\nnote -> @end`||#tag|plain text', 'name -> `@home\n~~\nowner -> x|y\ncount -> @``start|line1`nline2|@home\npath -> ?true\nname -> #-316', 'path -> @#tag\nowner -> #-143\nactive -> x|y\nsize -> `?maybe\n~~\nnote -> `#tag\nowner -> ?false\nactive -> ``start\n~~\nsize -> @\ncount -> a``b\nname -> ?true', 'tags -> ?false\nnote -> @#tag|red|?maybe\npath -> @?maybe|end`|']
MORE = [[{'path': 'x|y', 'active': '@home', 'note': '', 'owner': 'a`b'}, {'note': 'a`b', 'count': 208, 'owner': 'plain text', 'name': '#tag'}], [{'path': False, 'count': True, 'tags': ['?maybe', 'plain text'], 'owner': -195}], [{'owner': False, 'name': True, 'count': 'plain text', 'note': ['end|', '#tag', 'plain text']}], [{'name': '@home'}, {'owner': 'x|y', 'count': ['`start', 'line1\nline2', '@home'], 'path': True, 'name': -316}], [{'path': ['#tag'], 'owner': -143, 'active': 'x|y', 'size': '?maybe'}, {'note': '#tag', 'owner': False, 'active': '`start'}, {'size': [], 'count': 'a`b', 'name': True}], [{'tags': False, 'note': ['#tag', 'red', '?maybe'], 'path': ['?maybe', 'end|']}]]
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
