```python
def parse(text: str) -> list[dict]:
    records = []
    if not text:
        return records
    fields = text.split('\n')
    for i, line in enumerate(fields):
        if line == '%%':
            records.append({})
            continue
        if ' -> ' not in line:
            raise ValueError(f"malformed field line {i!r}")
        key, value = line.split(' -> ')
        if not key or not set(key) <= set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_'):
            raise ValueError(f"invalid key {key!r}")
        records[-1][key] = decode(value)
    return records


def dump(records: list[dict]) -> str:
    lines = []
    for record in records:
        for key, value in record.items():
            lines.append(f"{key} -> {encode(value)}")
        lines.append('%%')
    return '\n'.join(lines)


def decode(value: str):
    if value.startswith('#'):
        try:
            return int(value[1:])
        except ValueError:
            raise ValueError(f"bad integer {value!r}")
    if value == '?Y':
        return True
    if value == '?N':
        return False
    if value.startswith('@'):
        items = value[1:].split(',')
        for item in items:
            if not item:
                raise ValueError(f"empty list item in {value!r}")
        return [unescape(item) for item in items]
    return unescape(value)


def encode(value):
    if isinstance(value, int):
        return f"#{value}"
    if value is True:
        return '?Y'
    if value is False:
        return '?N'
    if isinstance(value, list):
        return '@' + ','.join(escape(item) for item in value)
    return escape(value)


def escape(s):
    s = s.replace('\\', '\\\\').replace('\n', '\\n')
    if s.startswith(('#', '?', '@')):
        s = '\\' + s
    return s


def unescape(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError("truncated escape")
            n = s[i + 1]
            if n == '\\':
                out.append('\\')
            elif n == 'n':
                out.append('\n')
            elif n == ',':
                out.append(',')
            else:
                raise ValueError(f"unknown escape \\{n}")
            i += 2
        else:
            out.append(c)
            i += 1
    return ''.join(out)
```