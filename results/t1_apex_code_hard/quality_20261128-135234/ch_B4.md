```python
def parse(text: str) -> list[dict]:
    records = []
    fields = []

    def finish_field():
        if not fields:
            return
        if ' -> ' not in fields[-1]:
            raise ValueError(f"no ' -> ' in field: {fields[-1]!r}")
        key, value = fields[-1].split(' -> ', 1)
        if not key or set(key) - set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_'):
            raise ValueError(f"bad key: {key!r}")
        fields.pop()
        records.append({key: decode(value)})

    for raw in text.split('\n'):
        if raw == '~~':
            finish_field()
        elif raw:
            fields.append(raw)
    finish_field()
    return records


def dump(records: list[dict]) -> str:
    parts = []
    for record in records:
        for key, value in record.items():
            parts.append(key + ' -> ' + encode(value))
    return '~~'.join(parts)


def encode(value):
    if isinstance(value, bool):
        return '?true' if value else '?false'
    if isinstance(value, int):
        return '#' + str(value)
    if isinstance(value, list):
        if not value:
            return '@'
        return '@' + '|'.join(encode(item) for item in value)
    s = str(value)
    if any(c in s for c in '\\#?@'):
        s = s.replace('\\', '\\\\')
        s = '?' + s if s[0] in '#?@' else s
    return s


def decode(value):
    if value.startswith('#'):
        try:
            return int(value[1:])
        except ValueError:
            raise ValueError(f"bad integer: {value!r}")
    if value == '?true':
        return True
    if value == '?false':
        return False
    if value.startswith('@'):
        items = value[1:].split('|') if len(value) > 1 else []
        for item in items:
            if not item:
                raise ValueError(f"empty list item in: {value!r}")
        return [decode(item) for item in items]
    return value
```