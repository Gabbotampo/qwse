```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split by %% lines
    # We need to handle the case where %% is on its own line
    lines = text.split('\n')
    
    # Group lines into records separated by %% lines
    records = []
    current_record = {}
    current_keys = []
    
    for line in lines:
        if line == '%%':
            if current_keys or current_record:
                records.append((current_keys, current_record))
                current_record = {}
                current_keys = []
        else:
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            current_record[key] = value
            current_keys.append(key)
    
    # Don't forget the last record if text doesn't end with %%
    if current_keys or current_record:
        records.append((current_keys, current_record))
    
    # Convert to list of dicts preserving key order
    result = []
    for keys, record in records:
        d = {}
        for k in keys:
            d[k] = record[k]
        result.append(d)
    
    return result


def _decode_value(encoded: str):
    """Decode an encoded value string to a Python value."""
    if encoded.startswith('#'):
        # Integer: # optionally signed decimal integer
        rest = encoded[1:]
        if not rest:
            raise ValueError(f"Bad integer: #{encoded}")
        try:
            return int(rest)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded}")
    elif encoded.startswith('?'):
        # Boolean: ?Y or ?N
        if encoded == '?Y':
            return True
        elif encoded == '?N':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded}")
    elif encoded.startswith('@'):
        # List: @ items separated by commas
        rest = encoded[1:]
        if rest == '':
            return []
        items = _decode_list_items(rest)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _decode_list_items(rest: str) -> list:
    """Decode list items from the part after @, handling escapes."""
    items = []
    current = []
    i = 0
    while i < len(rest):
        ch = rest[i]
        if ch == '\\' and i + 1 < len(rest):
            next_ch = rest[i + 1]
            if next_ch == ',':
                current.append(',')
                i += 2
            elif next_ch == '\\':
                current.append('\\')
                i += 2
            elif next_ch == 'n':
                current.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape in list item: \\{next_ch}")
        elif ch == ',':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    items.append(''.join(current))
    return items


def _decode_string(s: str) -> str:
    """Decode escape sequences in a string value."""
    result = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == '\\' and i + 1 < len(s):
            next_ch = s[i + 1]
            if next_ch == '\\':
                result.append('\\')
                i += 2
            elif next_ch == 'n':
                result.append('\n')
                i += 2
            elif next_ch in ('#', '?', '@'):
                # The extra \ before #, ?, @ is part of the encoding
                # but in the string value itself, it's just the character
                # Wait, let me re-read: "After escaping, a string value whose first character is #, ? or @ 
                # is written with one extra \ in front (the string #x is written \#x)"
                # So when we decode, \# becomes # in the string value.
                result.append(next_ch)
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_ch}")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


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
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and the extra \ for #, ?, @."""
    # First, escape backslashes and newlines
    # We need to escape \ to \\ and \n to \n
    # But we also need to handle the case where the first char is #, ?, @
    # In that case, we add an extra \ in front.
    
    # Step 1: Escape the string content
    escaped = []
    for ch in s:
        if ch == '\\':
            escaped.append('\\\\')
        elif ch == '\n':
            escaped.append('\\n')
        else:
            escaped.append(ch)
    escaped_str = ''.join(escaped)
    
    # Step 2: Check if first character of the original string is #, ?, or @
    if s and s[0] in ('#', '?', '@'):
        return '\\' + escaped_str
    return escaped_str


def _encode_list(lst: list) -> str:
    """Encode a list to its @... format."""
    if not lst:
        return '@'
    
    items = []
    for item in lst:
        if not isinstance(item, str):
            raise ValueError(f"List items must be non-empty strings, got {type(item)}")
        if not item:
            raise ValueError("List items must be non-empty strings")
        items.append(_encode_list_item(item))
    
    return '@' + ','.join(items)


def _encode_list_item(s: str) -> str:
    """Encode a single list item, handling escapes but NOT the extra \ for #, ?, @."""
    escaped = []
    for ch in s:
        if ch == '\\':
            escaped.append('\\\\')
        elif ch == '\n':
            escaped.append('\\n')
        elif ch == ',':
            escaped.append('\\,')
        else:
            escaped.append(ch)
    return ''.join(escaped)
```