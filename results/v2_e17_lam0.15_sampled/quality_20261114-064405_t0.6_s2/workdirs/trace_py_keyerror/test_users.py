from users import load_users
assert load_users('[{"name": "a", "age": 3}, {"name": "b"}, {"name": "c", "age": "41"}]') == {'a': 3, 'b': -1, 'c': 41}
assert load_users('[]') == {}
print('OK')
