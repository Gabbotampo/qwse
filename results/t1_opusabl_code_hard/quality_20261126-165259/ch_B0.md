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
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line!r}")
            key, val = line.split(' -> ', 1)
            current[key] = _decode_value(val)
    if current:
        records.append(current)
    return records


def dump(records: list[dict]) -> str:
    parts = []
    for rec in records:
        fields = []
        for key, val in rec.items():
            fields.append(f"{key} -> {_encode_value(val)}")
        parts.append('\n'.join(fields))
    return '%%\n'.join(parts)


def _decode_value(s: str):
    if s.startswith('#'):
        try:
            return int(s[1:])
        except ValueError:
            raise ValueError(f"Bad integer: {s!r}")
    if s.startswith('?'):
        if s == '?on':
            return True
        if s == '?off':
            return False
        raise ValueError(f"Unknown ? word: {s!r}")
    if s.startswith('@'):
        return _decode_list(s[1:])
    return _decode_string(s)


def _decode_list(s: str):
    items = []
    i = 0
    while i < len(s):
        if s[i] == ',':
            items.append('')
            i += 1
        elif s[i] == '\\':
            if i + 1 >= len(s):
                raise ValueError("Trailing backslash in list")
            c = s[i + 1]
            if c == ',':
                items.append(',')
                i += 2
            elif c == '\\':
                items.append('\\')
                i += 2
            elif c == 'n':
                items.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape in list: \\{c}")
        else:
            items.append(s[i])
            i += 1
    # Remove empty strings from list
    return [item for item in items if item]


def _decode_string(s: str):
    result = []
    i = 0
    while i < len(s):
        if s[i] == '\\':
            if i + 1 >= len(s):
                raise ValueError("Trailing backslash in string")
            c = s[i + 1]
            if c == '\\':
                result.append('\\')
                i += 2
            elif c == 'n':
                result.append('\n')
                i += 2
            elif c == '#':
                result.append('#')
                i += 2
            elif c == '?':
                result.append('?')
                i += 2
            elif c == '@':
                result.append('@')
                i += 2
            else:
                raise ValueError(f"Unknown escape in string: \\{c}")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _encode_value(val):
    if isinstance(val, int):
        return f"#{val}"
    if isinstance(val, bool):
        return "?on" if val else "?off"
    if isinstance(val, list):
        return "@" + ",".join(_encode_list_item(item) for item in val)
    return _encode_string(val)


def _encode_list_item(item: str) -> str:
    result = []
    for c in item:
        if c == '\\':
            result.append('\\\\')
        elif c == ',':
            result.append('\\,')
        elif c == '\n':
            result.append('\\n')
        else:
            result.append(c)
    return ''.join(result)


def _encode_string(s: str) -> str:
    result = []
    for c in s:
        if c == '\\':
            result.append('\\\\')
        elif c == '\n':
            result.append('\\n')
        elif c == '#' and (len(result) == 0 or result[-1] != '\\'):
            result.append('\\#')
        elif c == '?' and (len(result) == 0 or result[-1] != '\\'):
            result.append('\\?')
        elif c == '@' and (len(result) == 0 or result[-1] != '\\'):
            result.append('\\@')
        else:
            result.append(c)
    return ''.join(result)
```