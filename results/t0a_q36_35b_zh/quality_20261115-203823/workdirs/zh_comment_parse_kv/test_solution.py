from solution import parse_kv
assert parse_kv('name = 张三; url=http://a.cn/?x=1') == {'name': '张三', 'url': 'http://a.cn/?x=1'}
assert parse_kv('a=1;') == {'a': '1'}
assert parse_kv('') == {}
assert parse_kv(' k =  v ;; j=2 ') == {'k': 'v', 'j': '2'}
print('OK')
