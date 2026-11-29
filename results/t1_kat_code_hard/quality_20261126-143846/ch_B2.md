```python
def parse(text: str) -> list[dict]:
    if text == "":
        return []
    
    # Split into records by %%
    raw_records = text.split("%%")
    records = []
    for raw in raw_records:
        lines = raw.split("\n")
        # Filter out empty lines? No, the spec says each other line is one field.
        # But we need to handle the case where there might be trailing empty lines?
        # The spec says "Each other line is one field" - so every non-%% line is a field.
        # Let's process all lines.
        record = {}
        for line in lines:
            if " -> " not in line:
                raise ValueError(f"Invalid field line: {line!r}")
            key, encoded_value = line.split(" -> ", 1)
            record[key] = _decode_value(encoded_value)
        records.append(record)
    return records


def _decode_value(s: str):
    if s.startswith("#"):
        return _decode_int(s[1:])
    elif s.startswith("?Y"):
        return True
    elif s.startswith("?N"):
        return False
    elif s.startswith("@"):
        return _decode_list(s[1:])
    else:
        return _decode_string(s)


def _decode_int(s: str) -> int:
    try:
        return int(s)
    except ValueError:
        raise ValueError(f"Bad integer: #{s!r}")


def _decode_list(s: str) -> list:
    if s == "":
        return []
    items = _split_list_items(s)
    result = []
    for item in items:
        decoded = _decode_string(item)
        if not isinstance(decoded, str) or decoded == "":
            raise ValueError("List contains empty or non-string")
        result.append(decoded)
    return result


def _split_list_items(s: str) -> list:
    """Split by commas that are not escaped."""
    items = []
    current = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            next_c = s[i + 1]
            if next_c == ',':
                current.append(',')
                i += 2
                continue
            elif next_c == '\\':
                current.append('\\')
                i += 2
                continue
            else:
                raise ValueError(f"Unknown escape: \\{next_c}")
        elif c == ',':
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
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            next_c = s[i + 1]
            if next_c == 'n':
                result.append('\n')
                i += 2
                continue
            elif next_c == '\\':
                result.append('\\')
                i += 2
                continue
            elif next_c == ',':
                result.append(',')
                i += 2
                continue
            else:
                raise ValueError(f"Unknown escape: \\{next_c}")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    parts = []
    for record in records:
        lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            lines.append(f"{key} -> {encoded}")
        parts.append("\n".join(lines))
    return "%%\n".join(parts)


def _encode_value(value):
    if isinstance(value, int):
        return f"#{value}"
    elif value is True:
        return "?Y"
    elif value is False:
        return "?N"
    elif isinstance(value, list):
        return "@" + _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unsupported type: {type(value)}")


def _encode_list(items: list) -> str:
    encoded_items = [_encode_string_for_list(item) for item in items]
    return ",".join(encoded_items)


def _encode_string(s: str) -> str:
    """Encode a string value, adding extra backslash if it starts with #, ?, or @."""
    encoded = _escape_string(s)
    if encoded and encoded[0] in '#?@':
        encoded = '\\' + encoded
    return encoded


def _encode_string_for_list(item: str) -> str:
    """Encode a list item (no extra backslash for #, ?, @)."""
    return _escape_string(item)


def _escape_string(s: str) -> str:
    result = []
    for c in s:
        if c == '\\':
            result.append('\\\\')
        elif c == '\n':
            result.append('\\n')
        elif c == ',':
            result.append('\\,')
        else:
            result.append(c)
    return ''.join(result)
```