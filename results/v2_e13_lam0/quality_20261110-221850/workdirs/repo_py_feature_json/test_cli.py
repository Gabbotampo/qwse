import io, json
from tool.cli import main
o = io.StringIO(); assert main(['users'], out=o) == 0
assert o.getvalue() == 'name\tage\nada\t36\nlinus\t29\n', o.getvalue()
o = io.StringIO(); assert main(['users', '--format', 'json'], out=o) == 0
assert json.loads(o.getvalue()) == [{'name': 'ada', 'age': 36}, {'name': 'linus', 'age': 29}], o.getvalue()
o = io.StringIO(); assert main(['users', '--format', 'table'], out=o) == 0
assert o.getvalue().startswith('name\tage')
print('OK')
