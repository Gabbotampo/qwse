```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split into lines, preserving empty lines if any (though spec says no blank lines)
    lines = text.split('\n')
    
    # Remove trailing empty string if text ends with newline? 
    # The spec says dump writes no trailing newline, so text from dump won't have trailing \n.
    # But parse should handle it robustly. Let's split and filter out the separator lines.
    
    # Split by '~~' lines to get record groups
    record_groups = []
    current_group = []
    for line in lines:
        if line == '~~':
            record_groups.append(current_group)
            current_group = []
        else:
            current_group.append(line)
    # Don't forget the last group
    record_groups.append(current_group)
    
    # Filter out empty groups (from trailing ~~ or empty text)
    # Actually, if text is empty, lines is [''], record_groups is [['']], which should yield []
    # Let's handle empty groups properly
    
    records = []
    for group in record_groups:
        # Filter out empty strings that might result from trailing newlines
        # But we need to be careful: an empty line could be a valid field? No, fields have "key -> value"
        # Let's process each group into a dict
        if not group:
            continue
        record = {}
        for line in group:
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            record[key] = value
        records.append(record)
    
    return records


def _decode_value(encoded: str):
    """Decode an encoded value string to a Python value."""
    if encoded.startswith('#'):
        # Integer: # optionally signed decimal integer
        int_str = encoded[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
    elif encoded.startswith('?'):
        # Boolean: ?on or ?off
        if encoded == '?on':
            return True
        elif encoded == '?off':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded}")
    elif encoded.startswith('@'):
        # List: @ items separated by ;
        if encoded == '@':
            return []
        items_str = encoded[1:]
        items = _decode_list_items(items_str)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _decode_string(s: str) -> str:
    """Decode escape sequences in a string value."""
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
                raise ValueError("Trailing ^ in string")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _decode_list_items(items_str: str) -> list[str]:
    """Decode the items inside a list (after the @)."""
    # Split by ; but respect ^; as literal semicolon
    items = []
    current = []
    i = 0
    while i < len(items_str):
        if items_str[i] == '^' and i + 1 < len(items_str) and items_str[i + 1] == ';':
            current.append(';')
            i += 2
        elif items_str[i] == ';':
            items.append(''.join(current))
            current = []
            i += 1
        elif items_str[i] == '^' and i + 1 < len(items_str) and items_str[i + 1] == '^':
            current.append('^')
            i += 2
        elif items_str[i] == '^' and i + 1 < len(items_str) and items_str[i + 1] == 'n':
            current.append('\n')
            i += 2
        else:
            current.append(items_str[i])
            i += 1
    items.append(''.join(current))
    
    # Validate: no empty strings, all strings
    for item in items:
        if not isinstance(item, str):
            raise ValueError("List item is not a string")
        if item == '':
            raise ValueError("List item is empty")
    return items


def dump(records: list[dict]) -> str:
    """Dump a list of records to the record format string."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        record_lines = []
        for key, value in record.items():
            encoded_value = _encode_value(value)
            record_lines.append(f"{key} -> {encoded_value}")
        parts.append('\n'.join(record_lines))
    
    return '~~\n'.join(parts)


def _encode_value(value) -> str:
    """Encode a Python value to its string representation."""
    if isinstance(value, bool):
        return '?on' if value else '?off'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_string(s: str) -> str:
    """Encode a string value with escapes."""
    result = []
    for ch in s:
        if ch == '^':
            result.append('^^')
        elif ch == '\n':
            result.append('^n')
        elif ch == ';':
            # In string values, ; is literal, no escape needed? 
            # Wait, the spec says: In strings and list items, ^^ is literal ^ and ^n is newline.
            # In list items ^; is literal ;. But in strings, is ; escaped?
            # The spec says: "In strings and list items, ^^ is a literal ^ and ^n is a newline. In list items ^; is a literal ;"
            # This implies that in strings, ; does NOT need escaping, but in list items, ; does need escaping if it's literal.
            # Wait, let me re-read: "In strings and list items, ^^ is a literal ^ and ^n is a newline. In list items ^; is a literal ;"
            # So in strings, ; is just ;. In list items, ; separates items, so ^; is used for literal ;.
            # But what if a string contains ;? It's written as ;. What if a list item contains ;? It's written as ^;.
            # So for strings, we only need to escape ^ and \n.
            result.append(';')
        else:
            result.append(ch)
    
    encoded = ''.join(result)
    
    # Check if the first character is #, ?, or @
    if encoded and encoded[0] in ('#', '?', '@'):
        encoded = '^' + encoded
    
    return encoded


def _encode_list(lst: list) -> str:
    """Encode a list value."""
    if not lst:
        return '@'
    
    items = []
    for item in lst:
        if not isinstance(item, str):
            raise ValueError("List item is not a string")
        if item == '':
            raise ValueError("List item is empty")
        items.append(_encode_list_item(item))
    
    return '@' + ';'.join(items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item."""
    result = []
    for ch in item:
        if ch == '^':
            result.append('^^')
        elif ch == '\n':
            result.append('^n')
        elif ch == ';':
            result.append('^;')
        else:
            result.append(ch)
    
    encoded = ''.join(result)
    
    # List items never get the extra ^ even if they start with #, ?, @
    return encoded
```