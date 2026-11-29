```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by lines, but we need to handle the ~~ separator
    lines = text.split('\n')
    
    # Remove trailing empty line if present (since dump doesn't add trailing newline, but split might create one)
    # Actually, let's process carefully.
    
    records = []
    current_record = {}
    
    for line in lines:
        if line == '~~':
            if current_record:
                records.append(current_record)
                current_record = {}
            # If there's a trailing ~~ with no record after, we might have an empty record?
            # The spec says records are separated by ~~. So if we have "a -> 1\n~~\n", that's one record.
            # If we have "a -> 1\n~~\nb -> 2\n", that's two records.
            # If we have "~~\n", that could be an empty record? Let's think.
            # Actually, let's collect all fields between ~~ separators.
        elif line == '':
            # Empty line could be part of the format? The spec says "no blank lines anywhere" in dump.
            # But during parsing, we might encounter empty lines. Let's treat them as potential field lines or separators.
            # Actually, the spec says "Each other line is one field". So empty lines are fields? No, a field line has " -> ".
            # An empty line without " -> " would be invalid? Let's check.
            # Actually, let's just process non-~~ lines as field lines.
            pass
        else:
            # Parse the field line
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Handle the last record if there's no trailing ~~
    if current_record:
        records.append(current_record)
    
    # Also handle case where text ends with ~~ and there's an empty record after
    # Actually, let's reconsider. If text is "a -> 1\n~~\n", lines are ['a -> 1', '~~', ''].
    # The '' at the end might indicate an empty record? Or it's just the end.
    # Let's check: if we have "a -> 1\n~~", lines are ['a -> 1', '~~']. current_record is {'a': 1}, appended.
    # If we have "a -> 1\n~~\n", lines are ['a -> 1', '~~', '']. After '~~', current_record is {}, and '' is not a field.
    # Hmm, let's think differently. Let's split the text by '~~' lines.
    
    # Reset and do it properly
    records = []
    current_record = {}
    has_content = False
    
    for line in lines:
        if line == '~~':
            if has_content or current_record:
                records.append(current_record)
                current_record = {}
                has_content = False
            else:
                # Empty record before ~~
                records.append({})
                current_record = {}
        elif line == '':
            # Empty line, skip or treat as no-op
            pass
        else:
            has_content = True
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Handle last record
    if has_content or current_record:
        records.append(current_record)
    
    return records


def _decode_value(encoded_value: str) -> object:
    """Decode an encoded value string to a Python object."""
    if encoded_value.startswith('#'):
        # Integer
        try:
            return int(encoded_value[1:])
        except ValueError:
            raise ValueError(f"Bad integer: {encoded_value}")
    elif encoded_value.startswith('?'):
        # Boolean
        if encoded_value == '?on':
            return True
        elif encoded_value == '?off':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded_value}")
    elif encoded_value.startswith('@'):
        # List
        if encoded_value == '@':
            return []
        items_str = encoded_value[1:]
        items = _decode_list_items(items_str)
        return items
    else:
        # String
        return _decode_string(encoded_value)


def _decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(s):
        if s[i] == '^':
            if i + 1 < len(s):
                next_char = s[i + 1]
                if next_char == '^':
                    result.append('^')
                    i += 2
                elif next_char == 'n':
                    result.append('\n')
                    i += 2
                elif next_char == ';':
                    result.append(';')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: ^{next_char}")
            else:
                raise ValueError("Trailing ^")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _decode_list_items(items_str: str) -> list[str]:
    """Decode the items inside a list, handling escapes and separators."""
    items = []
    current_item = []
    i = 0
    while i < len(items_str):
        if items_str[i] == '^':
            if i + 1 < len(items_str):
                next_char = items_str[i + 1]
                if next_char == '^':
                    current_item.append('^')
                    i += 2
                elif next_char == 'n':
                    current_item.append('\n')
                    i += 2
                elif next_char == ';':
                    current_item.append(';')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape in list: ^{next_char}")
            else:
                raise ValueError("Trailing ^ in list")
        elif items_str[i] == ';':
            items.append(''.join(current_item))
            current_item = []
            i += 1
        else:
            current_item.append(items_str[i])
            i += 1
    items.append(''.join(current_item))
    return items


def dump(records: list[dict]) -> str:
    """Dump a list of records to the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded_value = _encode_value(value)
            field_lines.append(f"{key} -> {encoded_value}")
        parts.append('\n'.join(field_lines))
    
    return '~~\n'.join(parts)


def _encode_value(value: object) -> str:
    """Encode a Python object to its string representation."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return "?on" if value else "?off"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and the extra ^ for special first chars."""
    # First, escape the string
    escaped = _escape_string(s)
    
    # Check if the first character is #, ?, or @
    if escaped and escaped[0] in ('#', '?', '@'):
        return f"^{escaped}"
    return escaped


def _escape_string(s: str) -> str:
    """Escape special characters in a string."""
    result = []
    for ch in s:
        if ch == '^':
            result.append('^^')
        elif ch == '\n':
            result.append('^n')
        elif ch == ';':
            result.append('^;')
        else:
            result.append(ch)
    return ''.join(result)


def _encode_list(lst: list) -> str:
    """Encode a list to its string representation."""
    if not lst:
        return "@"
    items = []
    for item in lst:
        # List items never get the extra ^
        escaped_item = _escape_string(item)
        items.append(escaped_item)
    return "@" + ";".join(items)
```