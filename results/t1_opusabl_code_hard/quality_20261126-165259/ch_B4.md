```python
def parse(text: str) -> list[dict]:
    if not text:
        return []
    records = []
    current = {}
    for line in text.split('\n'):
        if line == '~~':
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
    return '~~\n'.join(parts)


def _decode_value(s: str):
    if s.startswith('#'):
        return _decode_int(s)
    if s.startswith('?'):
        return _decode_bool(s)
    if s.startswith('@'):
        return _decode_list(s)
    return _decode_str(s)


def _decode_int(s: str) -> int:
    try:
        return int(s[1:])
    except ValueError:
        raise ValueError(f"Bad integer: {s!r}")


def _decode_bool(s: str) -> bool:
    if s == '?true':
        return True
    if s == '?false':
        return False
    raise ValueError(f"Unknown ? word: {s!r}")


def _decode_list(s: str) -> list[str]:
    if s == '@':
        return []
    items = s[1:].split('|')
    return [_decode_str(item) for item in items]


def _decode_str(s: str) -> str:
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '`':
            if i + 1 >= len(s):
                raise ValueError(f"Trailing backtick in {s!r}")
            nc = s[i + 1]
            if nc == '`':
                result.append('`')
                i += 2
            elif nc == 'n':
                result.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape in {s!r}")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def _encode_value(val):
    if isinstance(val, int):
        return f"#{val}"
    if isinstance(val, bool):
        return '?true' if val else '?false'
    if isinstance(val, list):
        return _encode_list(val)
    return _encode_str(val)


def _encode_list(items: list[str]) -> str:
    if not items:
        return '@'
    return '@' + '|'.join(_encode_str(item) for item in items)


def _encode_str(s: str) -> str:
    # Check if we need the extra backtick prefix
    needs_prefix = s and s[0] in '#?@'
    # Encode the string content
    encoded = _encode_str_content(s)
    if needs_prefix:
        return f'`{encoded}'
    return encoded


def _encode_str_content(s: str) -> str:
    result = []
    for c in s:
        if c == '`':
            result.append('``')
        elif c == '\n':
            result.append('`n')
        else:
            result.append(c)
    return ''.join(result)
```