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
        for k, v in rec.items():
            fields.append(f"{k} -> {_encode_value(v)}")
        parts.append('\n'.join(fields))
    return '%%\n'.join(parts)


def _decode_value(s: str):
    if s.startswith('#'):
        return int(s[1:])
    if s.startswith('?'):
        if s == '?Y':
            return True
        if s == '?N':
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
            elif c == '\\':
                items.append('\\')
            elif c == 'n':
                items.append('\n')
            else:
                raise ValueError(f"Unknown escape in list: \\{c}")
            i += 2
        else:
            items.append(s[i])
            i += 1
    return items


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
            elif c == 'n':
                result.append('\n')
            elif c == '#':
                result.append('#')
            elif c == '?':
                result.append('?')
            elif c == '@':
                result.append('@')
            else:
                raise ValueError(f"Unknown escape in string: \\{c}")
            i += 2
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _encode_value(v):
    if isinstance(v, int):
        return f"#{v}"
    if isinstance(v, bool):
        return '?Y' if v else '?N'
    if isinstance(v, list):
        return '@' + ','.join(_encode_list_item(item) for item in v)
    return _encode_string(v)


def _encode_list_item(s: str) -> str:
    parts = []
    for c in s:
        if c == ',':
            parts.append('\\,')
        elif c == '\\':
            parts.append('\\\\')
        elif c == '\n':
            parts.append('\\n')
        else:
            parts.append(c)
    return ''.join(parts)


def _encode_string(s: str) -> str:
    # Check if first char is #, ?, or @ and needs escaping
    if s and s[0] in '#?@':
        # Check if it's a special marker that needs the extra backslash
        # The rule: after escaping, if the first character is #, ?, or @,
        # write one extra \ in front. This is the only place where \ may precede #, ?, or @.
        # So we need to check if the first character (after any escape processing) is #, ?, or @.
        # Since we're encoding, we just check the raw first character.
        parts = ['\\']
    else:
        parts = []
    
    for c in s:
        if c == '\\':
            parts.append('\\\\')
        elif c == '\n':
            parts.append('\\n')
        elif c == '#':
            parts.append('\\#')
        elif c == '?':
            parts.append('\\?')
        elif c == '@':
            parts.append('\\@')
        else:
            parts.append(c)
    
    return ''.join(parts)
```