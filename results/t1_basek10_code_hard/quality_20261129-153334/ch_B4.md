```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split by lines, but we need to handle the ~~ separator
    # First, split the text into lines
    lines = text.split('\n')
    
    # Remove trailing empty line if present (since dump doesn't add trailing newline, 
    # but split might create an extra empty string at the end if text ends with \n)
    # Actually, let's be careful. The format says records are separated by a line consisting exactly of ~~.
    # Each other line is one field.
    
    # We'll process lines to build records.
    records = []
    current_record = {}
    
    for line in lines:
        if line == '~~':
            if current_record:
                records.append(current_record)
                current_record = {}
        elif line == '':
            # Empty line? The spec says "no blank lines anywhere" in dump, but parse should handle?
            # Actually, the spec says dump puts no blank lines anywhere. So empty lines might not occur.
            # But let's treat empty line as potentially part of the format or ignore?
            # Looking at the spec: "Each other line is one field". So empty lines are not fields.
            # However, if we have an empty line between records, it might be ignored.
            # Let's skip empty lines.
            continue
        else:
            # Parse the field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Don't forget the last record if text doesn't end with ~~
    if current_record:
        records.append(current_record)
    
    return records


def _decode_value(encoded_value: str) -> object:
    """Decode an encoded value string to a Python object."""
    # Check for escape character at the beginning
    # The escape character is backtick `
    # We need to unescape the string first, then interpret the type.
    
    # First, unescape the string
    unescaped = _unescape(encoded_value)
    
    # Now determine the type based on the first character of the unescaped string
    if unescaped.startswith('#'):
        # Integer: # followed by optionally signed decimal integer
        int_str = unescaped[1:]
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: {unescaped}")
    elif unescaped.startswith('?'):
        # Boolean: ?true or ?false
        bool_str = unescaped[1:]
        if bool_str == 'true':
            return True
        elif bool_str == 'false':
            return False
        else:
            raise ValueError(f"Unknown ? word: {unescaped}")
    elif unescaped.startswith('@'):
        # List: @ followed by items separated by |
        items_str = unescaped[1:]
        if items_str == '':
            return []
        # Split by |, but we need to handle escaped | in list items
        # Actually, the unescaping already handled escapes, so we can split by |
        items = items_str.split('|')
        # Each item is a non-empty string
        return items
    else:
        # String
        return unescaped


def _unescape(s: str) -> str:
    """Unescape a string, handling backtick escapes."""
    result = []
    i = 0
    while i < len(s):
        if s[i] == '`':
            if i + 1 < len(s):
                next_char = s[i + 1]
                if next_char == '`':
                    result.append('`')
                    i += 2
                elif next_char == 'n':
                    result.append('\n')
                    i += 2
                elif next_char == '|':
                    result.append('|')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: ` followed by {next_char}")
            else:
                raise ValueError("Unknown escape: ` at end of string")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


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
    """Encode a Python object to the encoded value string."""
    if isinstance(value, bool):
        # Note: bool is a subclass of int, so check bool first
        return '?true' if value else '?false'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        # List of non-empty strings
        if not value:
            return '@'
        items = [_encode_list_item(item) for item in value]
        return '@' + '|'.join(items)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_list_item(item: str) -> str:
    """Encode a list item string."""
    # List items never get the extra backtick before #, ?, @
    return _escape_string(item, is_list_item=True)


def _encode_string(s: str) -> str:
    """Encode a string value."""
    escaped = _escape_string(s, is_list_item=False)
    # If the first character of the unescaped string is #, ?, or @,
    # we need to add an extra backtick in front.
    # But wait, the spec says: "After escaping, a string value whose first character is #, ? or @ 
    # is written with one extra ` in front (the string #x is written ``#x`)"
    # So we check the original string's first character, not the escaped one.
    if s and s[0] in ('#', '?', '@'):
        return '`' + escaped
    return escaped


def _escape_string(s: str, is_list_item: bool = False) -> str:
    """Escape a string, handling backticks, newlines, and pipes."""
    result = []
    for char in s:
        if char == '`':
            result.append('``')
        elif char == '\n':
            result.append('`n')
        elif char == '|' and is_list_item:
            result.append('`|')
        else:
            result.append(char)
    return ''.join(result)
```