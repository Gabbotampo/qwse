```python
def parse(text: str) -> list[dict]:
    records = []
    fields = []

    def finish_field():
        if not fields:
            return
        if ' -> ' not in fields[-1]:
            raise ValueError("malformed field line: %r" % fields[-1])
        key, value = fields[-1].split(' -> ', 1)
        if not key or set(key) - set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_'):
            raise ValueError("invalid key: %r" % key)
        fields.pop()
        records.append({key: decode(value)})

    for raw in text.split('\n'):
        if raw == '~~':
            finish_field()
            records.append({})
        elif raw == '':
            finish_field()
        else:
            fields.append(raw)
    finish_field()

    # An empty text yields no records; a trailing separator leaves one empty
    # record, which dumps back as the same text.
    if records == [{}]:
        records = []
    return records


def dump(records: list[dict]) -> str:
    parts = []
    for record in records:
        for key, value in record.items():
            parts.append(key + ' -> ' + encode(value))
    if parts:
        parts.append('~~')
    return '\n'.join(parts)


def encode(value):
    if isinstance(value, bool):
        return '?on' if value else '?off'
    if isinstance(value, int):
        return '#' + str(value)
    if isinstance(value, list):
        return '@' + ';'.join(encode_item(item) for item in value)
    return '# ' + value if value == '' else '#' + value


def encode_item(item):
    s = item.replace('^', '^^').replace('\n', '^n').replace(';', '^;')
    if s and s[0] in '#?@':
        s = '^' + s
    return s


def decode(value):
    if value.startswith('#'):
        if value == '# ':
            return ''
        body = value[1:]
        if body == '':
            raise ValueError("bad integer: %r" % value)
        try:
            return int(body)
        except ValueError:
            raise ValueError("bad integer: %r" % value)
    if value == '?on':
        return True
    if value == '?off':
        return False
    if value.startswith('@'):
        return [decode_item(item) for item in value[1:].split(';') if item]
    return value


def decode_item(item):
    s = item.replace('^^', '^').replace('^n', '\n').replace('^;', ';')
    if s and s[0] == '^':
        s = s[1:]
    if s and s[0] in '#?@':
        raise ValueError("unknown escape: %r" % item)
    return s
```