```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split by lines, but we need to handle the %% separator carefully
    # The text may or may not end with a newline
    lines = text.split('\n')
    
    # Remove trailing empty string if text ends with newline
    if lines and lines[-1] == '':
        lines = lines[:-1]
    
    records = []
    current_record = None
    
    for line in lines:
        if line == '%%':
            if current_record is not None:
                records.append(current_record)
                current_record = None
            else:
                # Empty record? Actually, %% separates records.
                # If we have consecutive %%, that means an empty record in between?
                # Let's think: "a -> 1\n%%\n%%\nb -> 2" should give [{a:1}, {}, {b:2}]
                # But wait, if current_record is None and we see %%, it means the previous record was already added.
                # So we need to add an empty record.
                records.append({})
        else:
            if current_record is None:
                current_record = {}
            # Parse field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            idx = line.index(' -> ')
            key = line[:idx]
            encoded_value = line[idx + 4:]  # after ' -> '
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Don't forget the last record if text doesn't end with %%
    if current_record is not None:
        records.append(current_record)
    
    return records


def _decode_value(encoded: str):
    """Decode an encoded value string to a Python value."""
    if encoded.startswith('#'):
        # Integer
        int_str = encoded[1:]
        if int_str == '':
            raise ValueError(f"Bad integer: #{encoded[1:]}")
        try:
            return int(int_str, 10)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
    elif encoded.startswith('?'):
        # Boolean
        if encoded == '?Y':
            return True
        elif encoded == '?N':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded}")
    elif encoded.startswith('@'):
        # List
        rest = encoded[1:]
        if rest == '':
            return []
        items = _decode_list_items(rest)
        return items
    else:
        # String
        return _decode_string(encoded)


def _decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            next_c = s[i + 1]
            if next_c == '\\':
                result.append('\\')
                i += 2
            elif next_c == 'n':
                result.append('\n')
                i += 2
            elif next_c == ',':
                result.append(',')
                i += 2
            elif next_c == '#':
                result.append('#')
                i += 2
            elif next_c == '?':
                result.append('?')
                i += 2
            elif next_c == '@':
                result.append('@')
                i += 2
            elif next_c == '\\':
                result.append('\\')
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_c}")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def _decode_list_items(s: str) -> list:
    """Decode list items from the part after @."""
    items = []
    current = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            next_c = s[i + 1]
            if next_c == '\\':
                current.append('\\')
                i += 2
            elif next_c == 'n':
                current.append('\n')
                i += 2
            elif next_c == ',':
                current.append(',')
                i += 2
            elif next_c == '#':
                current.append('#')
                i += 2
            elif next_c == '?':
                current.append('?')
                i += 2
            elif next_c == '@':
                current.append('@')
                i += 2
            elif next_c == '\\':
                current.append('\\')
                i += 2
            else:
                raise ValueError(f"Unknown escape in list item: \\{next_c}")
        elif c == ',':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(c)
            i += 1
    items.append(''.join(current))
    return items


def dump(records: list[dict]) -> str:
    """Dump records to the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(f"{key} -> {encoded}")
        parts.append('\n'.join(field_lines))
    
    return '%%\n'.join(parts)


def _encode_value(value) -> str:
    """Encode a Python value to its string representation."""
    if isinstance(value, bool):
        return '?Y' if value else '?N'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        if not value:
            return '@'
        items = [_encode_list_item(item) for item in value]
        return '@' + ','.join(items)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and special first characters."""
    # First, escape backslashes and newlines
    escaped = []
    for c in s:
        if c == '\\':
            escaped.append('\\\\')
        elif c == '\n':
            escaped.append('\\n')
        else:
            escaped.append(c)
    result = ''.join(escaped)
    
    # If the first character of the original string is #, ?, or @,
    # we need to add an extra \ in front in the encoded form.
    # But wait, the rule says: "After escaping, a string value whose first character is #, ? or @ 
    # is written with one extra \ in front (the string #x is written \#x)"
    # So we check the original string's first character.
    if s and s[0] in ('#', '?', '@'):
        result = '\\' + result
    
    return result


def _encode_list_item(item: str) -> str:
    """Encode a list item string, handling escapes but NOT the extra \ for special first chars."""
    escaped = []
    for c in item:
        if c == '\\':
            escaped.append('\\\\')
        elif c == '\n':
            escaped.append('\\n')
        elif c == ',':
            escaped.append('\\,')
        else:
            escaped.append(c)
    return ''.join(escaped)
```