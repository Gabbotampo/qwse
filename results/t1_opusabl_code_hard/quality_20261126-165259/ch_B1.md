```python
def parse(text: str) -> list[dict]:
    if not text:
        return []
    records = []
    current = {}
    for line in text.split('\n'):
        if line == '%%':
            records.append(current)
            current = {}
        else:
            if '=' not in line:
                raise ValueError(f"Field line without '=': {line!r}")
            key, value = line.split('=', 1)
            current[key] = _decode_value(value)
    if current:
        records.append(current)
    return records


def dump(records: list[dict]) -> str:
    parts = []
    for record in records:
        fields = []
        for key, value in record.items():
            fields.append(f"{key}={_encode_value(value)}")
        parts.append('\n'.join(fields))
    return '%%\n'.join(parts)


def _decode_value(s: str):
    if s.startswith('#'):
        return _decode_int(s[1:])
    if s.startswith('?'):
        return _decode_bool(s[1:])
    if s.startswith('@'):
        return _decode_list(s[1:])
    return _decode_string(s)


def _decode_int(s: str) -> int:
    try:
        return int(s)
    except ValueError:
        raise ValueError(f"Bad integer: {s!r}")


def _decode_bool(s: str) -> bool:
    if s == 'true':
        return True
    if s == 'false':
        return False
    raise ValueError(f"Unknown ? word: {s!r}")


def _decode_list(s: str) -> list[str]:
    if s == '':
        return []
    items = _split_list_items(s)
    return [_decode_string(item) for item in items]


def _split_list_items(s: str) -> list[str]:
    items = []
    current = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            nc = s[i + 1]
            if nc == ';':
                current.append(';')
                i += 2
            elif nc == '\\':
                current.append('\\')
                i += 2
            elif nc == 'n':
                current.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{nc}")
        elif c == ';':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(c)
            i += 1
    items.append(''.join(current))
    return items


def _decode_string(s: str) -> str:
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            nc = s[i + 1]
            if nc == '\\':
                result.append('\\')
                i += 2
            elif nc == 'n':
                result.append('\n')
                i += 2
            elif nc in ('#', '?', '@'):
                result.append(nc)
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{nc}")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def _encode_value(value):
    if isinstance(value, int):
        return f"#{value}"
    if isinstance(value, bool):
        return f"?{'true' if value else 'false'}"
    if isinstance(value, list):
        return '@' + _encode_list(value)
    return _encode_string(value)


def _encode_list(items: list[str]) -> str:
    return ';'.join(_encode_list_item(item) for item in items)


def _encode_list_item(item: str) -> str:
    result = []
    for c in item:
        if c == '\\':
            result.append('\\\\')
        elif c == '\n':
            result.append('\\n')
        elif c == ';':
            result.append('\\;')
        else:
            result.append(c)
    return ''.join(result)


def _encode_string(s: str) -> str:
    # Check if the first character is #, ?, or @
    if s and s[0] in ('#', '?', '@'):
        result = ['\\']
    else:
        result = []
    for c in s:
        if c == '\\':
            result.append('\\\\')
        elif c == '\n':
            result.append('\\n')
        else:
            result.append(c)
    return ''.join(result)
```