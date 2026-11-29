```python
def parse(text: str) -> list[dict]:
    if not text:
        return []
    
    # Split into record blocks by lines that are exactly "~~"
    lines = text.split('\n')
    record_lines = []
    current = []
    for line in lines:
        if line == '~~':
            if current:
                record_lines.append(current)
                current = []
        else:
            current.append(line)
    if current:
        record_lines.append(current)
    
    records = []
    for rec_lines in record_lines:
        rec = {}
        for line in rec_lines:
            if ' -> ' not in line:
                raise ValueError(f"Invalid field line: {line!r}")
            key, val_str = line.split(' -> ', 1)
            rec[key] = _parse_value(val_str)
        records.append(rec)
    return records


def _parse_value(s: str) -> object:
    if s.startswith('#'):
        return _parse_int(s[1:])
    elif s.startswith('?'):
        return _parse_bool(s)
    elif s.startswith('@'):
        return _parse_list(s[1:])
    else:
        return _unescape_str(s)


def _parse_int(s: str) -> int:
    try:
        return int(s)
    except ValueError:
        raise ValueError(f"Bad integer: #{s!r}")


def _parse_bool(s: str) -> bool:
    if s == '?on':
        return True
    elif s == '?off':
        return False
    else:
        raise ValueError(f"Unknown ? word: {s!r}")


def _parse_list(s: str) -> list[str]:
    if s == '':
        return []
    items = s.split(';')
    result = []
    for item in items:
        if item == '':
            raise ValueError("Empty list item")
        result.append(_unescape_str(item))
    return result


def _unescape_str(s: str) -> str:
    result = []
    i = 0
    while i < len(s):
        if s[i] == '^':
            if i + 1 >= len(s):
                raise ValueError("Trailing escape")
            c = s[i + 1]
            if c == '^':
                result.append('^')
            elif c == 'n':
                result.append('\n')
            elif c == ';':
                result.append(';')
            else:
                raise ValueError(f"Unknown escape: ^{c}")
            i += 2
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    parts = []
    for rec in records:
        lines = []
        for key, val in rec.items():
            lines.append(f"{key} -> {_encode_value(val)}")
        parts.append('\n'.join(lines))
    return '\n~~\n'.join(parts)


def _encode_value(val) -> str:
    if isinstance(val, int):
        return f"#{val}"
    elif isinstance(val, bool):
        return '?on' if val else '?off'
    elif isinstance(val, list):
        return '@' + _encode_list(val)
    elif isinstance(val, str):
        return _encode_str(val)
    else:
        raise TypeError(f"Unsupported type: {type(val)}")


def _encode_list(items: list[str]) -> str:
    return ';'.join(_encode_str(item) for item in items)


def _encode_str(s: str) -> str:
    # First, escape ^ and ; and newlines
    escaped = []
    for c in s:
        if c == '^':
            escaped.append('^^')
        elif c == '\n':
            escaped.append('^n')
        elif c == ';':
            escaped.append('^;')
        else:
            escaped.append(c)
    result = ''.join(escaped)
    # If the original string's first char is #, ?, or @, prepend ^
    if s and s[0] in '#?@':
        result = '^' + result
    return result
```