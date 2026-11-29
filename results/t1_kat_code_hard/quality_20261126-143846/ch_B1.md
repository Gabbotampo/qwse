```python
def parse(text: str) -> list[dict]:
    if text == "":
        return []
    
    records = []
    blocks = text.split("%%")
    # Remove trailing empty block if text ends with %%
    if blocks and blocks[-1] == "":
        blocks = blocks[:-1]
    
    for block in blocks:
        record = {}
        lines = block.split("\n")
        for line in lines:
            if "=" not in line:
                raise ValueError(f"Field line without '=': {line!r}")
            key, value = line.split("=", 1)
            record[key] = _decode_value(value)
        records.append(record)
    return records


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    blocks = []
    for record in records:
        lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            lines.append(f"{key}={encoded}")
        blocks.append("\n".join(lines))
    return "%%\n".join(blocks)


def _decode_value(s: str):
    if s == "":
        return ""
    if s[0] == '#':
        return _decode_int(s[1:])
    if s[0] == '?':
        return _decode_bool(s[1:])
    if s[0] == '@':
        return _decode_list(s[1:])
    return _decode_string(s)


def _decode_int(s: str) -> int:
    try:
        return int(s)
    except ValueError:
        raise ValueError(f"Bad integer: #{s!r}")


def _decode_bool(s: str) -> bool:
    if s == "true":
        return True
    if s == "false":
        return False
    raise ValueError(f"Unknown ? word: ?{s!r}")


def _decode_list(s: str) -> list:
    if s == "":
        return []
    items = _split_list_items(s)
    result = []
    for item in items:
        if item == "":
            raise ValueError("List item is empty")
        result.append(_decode_string(item))
    return result


def _split_list_items(s: str) -> list:
    """Split on unescaped ;"""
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
                continue
            elif nc == '\\':
                current.append('\\')
                i += 2
                continue
            elif nc == 'n':
                current.append('\n')
                i += 2
                continue
            else:
                raise ValueError(f"Unknown escape: \\{nc!r}")
        elif c == ';':
            items.append(''.join(current))
            current = []
            i += 1
            continue
        else:
            current.append(c)
            i += 1
    items.append(''.join(current))
    return items


def _decode_string(s: str) -> str:
    """Decode escape sequences in a string value."""
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            nc = s[i + 1]
            if nc == '\\':
                result.append('\\')
                i += 2
                continue
            elif nc == 'n':
                result.append('\n')
                i += 2
                continue
            else:
                raise ValueError(f"Unknown escape: \\{nc!r}")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def _encode_value(value):
    if isinstance(value, int):
        return '#' + str(value)
    if isinstance(value, bool):
        return '?true' if value else '?false'
    if isinstance(value, list):
        return '@' + _encode_list(value)
    return _encode_string(value)


def _encode_list(items: list) -> str:
    encoded_items = [_encode_string_for_list_item(item) for item in items]
    return ';'.join(encoded_items)


def _encode_string_for_list_item(s: str) -> str:
    """Encode a string for use as a list item (no extra backslash before #/?/@)."""
    result = []
    for c in s:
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
    """Encode a string value, adding extra backslash before #/?/@ if needed."""
    # First, escape all backslashes and newlines
    escaped = []
    for c in s:
        if c == '\\':
            escaped.append('\\\\')
        elif c == '\n':
            escaped.append('\\n')
        else:
            escaped.append(c)
    result = ''.join(escaped)
    
    # If the decoded string starts with #, ?, or @, add a backslash before it
    if result and result[0] in '#?@':
        result = '\\' + result
    
    return result
```