def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split into lines, preserving empty lines if any (though spec says no blank lines)
    lines = text.split('\n')
    
    # Split records by lines that are exactly "~~"
    records = []
    current_record = {}
    current_keys = []
    
    for line in lines:
        if line == '~~':
            if current_record is not None:
                records.append((current_keys, current_record))
                current_record = {}
                current_keys = []
        else:
            # Parse field line: key:value
            colon_idx = line.find(':')
            if colon_idx == -1:
                raise ValueError(f"Field line without ':': {line!r}")
            key = line[:colon_idx]
            value_str = line[colon_idx + 1:]
            
            # Check key is valid (letters and _)
            if not key or not all(c.isalpha() or c == '_' for c in key):
                raise ValueError(f"Invalid key: {key!r}")
            
            # Parse the encoded value
            value = _parse_value(value_str)
            current_record[key] = value
            current_keys.append(key)
    
    # Don't forget the last record if text doesn't end with ~~
    if current_record is not None:
        records.append((current_keys, current_record))
    
    # Convert to list of dicts preserving key order
    result = []
    for keys, record in records:
        d = {}
        for k in keys:
            d[k] = record[k]
        result.append(d)
    
    return result


def _parse_value(value_str: str):
    """Parse an encoded value string into a Python value."""
    if not value_str:
        return ""
    
    first_char = value_str[0]
    
    if first_char == '#':
        # Integer: # optionally signed decimal integer
        int_str = value_str[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{value_str!r}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{value_str!r}")
    
    elif first_char == '?':
        # Boolean: ?yes or ?no
        if value_str == '?yes':
            return True
        elif value_str == '?no':
            return False
        else:
            raise ValueError(f"Unknown ? word: {value_str!r}")
    
    elif first_char == '@':
        # List: @item1,item2,... or @ for empty list
        rest = value_str[1:]
        if rest == '':
            return []
        # Parse list items, handling escapes
        items = _parse_list_items(rest)
        return items
    
    else:
        # String value
        return _parse_string(value_str)


def _parse_list_items(rest: str) -> list[str]:
    """Parse list items from the rest of an @ value, handling escapes."""
    items = []
    current = []
    i = 0
    while i < len(rest):
        c = rest[i]
        if c == '\\' and i + 1 < len(rest):
            next_c = rest[i + 1]
            if next_c == ',':
                current.append(',')
                i += 2
            elif next_c == '\\':
                current.append('\\')
                i += 2
            elif next_c == 'n':
                current.append('\n')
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


def _parse_string(value_str: str) -> str:
    """Parse a string value, handling escapes."""
    result = []
    i = 0
    while i < len(value_str):
        c = value_str[i]
        if c == '\\' and i + 1 < len(value_str):
            next_c = value_str[i + 1]
            if next_c == '\\':
                result.append('\\')
                i += 2
            elif next_c == 'n':
                result.append('\n')
                i += 2
            elif next_c in ('#', '?', '@'):
                # The extra \ before #, ?, @ is part of the escape syntax
                # When parsing, we keep the character as-is (the \ is just to escape it)
                result.append(next_c)
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_c}")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump records to the canonical text format."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(f"{key}:{encoded}")
        parts.append('\n'.join(field_lines))
    
    return '~~\n'.join(parts)


def _encode_value(value):
    """Encode a Python value to its canonical string representation."""
    if isinstance(value, bool):
        return '?yes' if value else '?no'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_list(items: list[str]) -> str:
    """Encode a list of strings to its canonical representation."""
    if not items:
        return "@"
    encoded_items = [_encode_list_item(item) for item in items]
    return "@" + ",".join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes but no extra \ before #, ?, @."""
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
    """Encode a string value to its canonical representation."""
    # Check if the first character is #, ?, or @
    if s and s[0] in ('#', '?', '@'):
        # Need to add extra \ before the first character
        # But we need to escape the first character properly
        first = s[0]
        rest = s[1:]
        # Escape the rest of the string
        escaped_rest = _escape_string_content(rest)
        return f"\\{first}{escaped_rest}"
    else:
        return _escape_string_content(s)


def _escape_string_content(s: str) -> str:
    """Escape the content of a string (not the first char if it's special)."""
    result = []
    for c in s:
        if c == '\\':
            result.append('\\\\')
        elif c == '\n':
            result.append('\\n')
        else:
            result.append(c)
    return ''.join(result)
