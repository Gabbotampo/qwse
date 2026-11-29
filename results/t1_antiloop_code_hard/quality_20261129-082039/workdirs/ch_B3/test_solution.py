from solution import parse, dump
TEXT = 'name -> ^?maybe\ntags -> @red\npath -> @#tag;line1^nline2\nsize -> ?off\ncount -> ^#tag\n~~\nname -> @red\nnote -> ^?maybe\ncount -> ?off\nowner -> ?off\n~~\ntags -> ^@home\npath -> ?on\nsize -> @?maybe;?maybe\nnote -> \n~~\nname -> @plain text;line1^nline2;plain text\ntags -> #37\n~~\nname -> ?on\nnote -> @a^^b'
RECS = [{'name': '?maybe', 'tags': ['red'], 'path': ['#tag', 'line1\nline2'], 'size': False, 'count': '#tag'}, {'name': ['red'], 'note': '?maybe', 'count': False, 'owner': False}, {'tags': '@home', 'path': True, 'size': ['?maybe', '?maybe'], 'note': ''}, {'name': ['plain text', 'line1\nline2', 'plain text'], 'tags': 37}, {'name': True, 'note': ['a^b']}]
assert parse(TEXT) == RECS, parse(TEXT)
assert dump(RECS) == TEXT, dump(RECS)
for recs in [[{'name': False, 'path': ['?maybe', 'red'], 'active': True}, {'size': '', 'note': 100, 'path': 'a^b', 'active': 352}, {'size': '#tag', 'owner': '@home', 'tags': 'x;y'}], [{'owner': 205, 'count': False, 'tags': '#tag', 'name': '?maybe'}, {'tags': '#tag', 'path': 'red', 'active': 'end;'}], [{'note': [], 'count': '', 'path': 'end;'}, {'size': ['plain text']}, {'name': [], 'note': -333, 'owner': '#tag'}], [{'size': '', 'tags': 'plain text', 'note': 452, 'active': -493}], [{'tags': True, 'note': '?maybe'}, {'owner': '^start', 'active': 262, 'path': []}, {'name': '@home'}], [{'owner': 398, 'note': ['@home', '@home']}]]:
    assert parse(dump(recs)) == recs, recs
CANON = ['name -> ?off\npath -> @?maybe;red\nactive -> ?on\n~~\nsize -> \nnote -> #100\npath -> a^^b\nactive -> #352\n~~\nsize -> ^#tag\nowner -> ^@home\ntags -> x;y', 'owner -> #205\ncount -> ?off\ntags -> ^#tag\nname -> ^?maybe\n~~\ntags -> ^#tag\npath -> red\nactive -> end;', 'note -> @\ncount -> \npath -> end;\n~~\nsize -> @plain text\n~~\nname -> @\nnote -> #-333\nowner -> ^#tag', 'size -> \ntags -> plain text\nnote -> #452\nactive -> #-493', 'tags -> ?on\nnote -> ^?maybe\n~~\nowner -> ^^start\nactive -> #262\npath -> @\n~~\nname -> ^@home', 'owner -> #398\nnote -> @@home;@home']
MORE = [[{'name': False, 'path': ['?maybe', 'red'], 'active': True}, {'size': '', 'note': 100, 'path': 'a^b', 'active': 352}, {'size': '#tag', 'owner': '@home', 'tags': 'x;y'}], [{'owner': 205, 'count': False, 'tags': '#tag', 'name': '?maybe'}, {'tags': '#tag', 'path': 'red', 'active': 'end;'}], [{'note': [], 'count': '', 'path': 'end;'}, {'size': ['plain text']}, {'name': [], 'note': -333, 'owner': '#tag'}], [{'size': '', 'tags': 'plain text', 'note': 452, 'active': -493}], [{'tags': True, 'note': '?maybe'}, {'owner': '^start', 'active': 262, 'path': []}, {'name': '@home'}], [{'owner': 398, 'note': ['@home', '@home']}]]
for t, r in zip(CANON, MORE):
    assert dump(r) == t, (dump(r), t)
    assert parse(t) == r
assert parse('') == [] and dump([]) == ''
for bad in ['nameoops', 'n -> #1x', 'n -> ?maybe', 'n -> a^q']:
    try:
        parse(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(('no ValueError', bad))
print('OK')
