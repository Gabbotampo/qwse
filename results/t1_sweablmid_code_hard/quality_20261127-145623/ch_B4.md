```python
def parse(text: str) -> list[dict]:
    """Parse the custom record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by record separator
    # Records are separated by a line consisting exactly of '~~'
    # We need to split the text into records based on lines that are exactly '~~'
    
    lines = text.split('\n')
    records = []
    current_record = {}
    record_started = False
    
    for line in lines:
        if line == '~~':
            if record_started:
                records.append(current_record)
                current_record = {}
                record_started = False
        else:
            if line == '':
                # Empty line? The spec says no blank lines anywhere in dump output
                # But during parse, we might encounter empty lines? Let's handle them.
                # Actually, the spec says "no blank lines anywhere" for dump, but parse should handle valid input.
                # Let's skip empty lines or treat them as part of the record?
                # Looking at the format: each non-separator line is one field.
                # So empty lines might be invalid or just skipped.
                # Let's assume empty lines are not part of the format and skip them.
                continue
            record_started = True
            # Parse the field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, value_str = line.split(' -> ', 1)
            value = decode_value(value_str)
            current_record[key] = value
    
    # Don't forget the last record if text doesn't end with ~~
    if record_started and current_record:
        records.append(current_record)
    
    return records


def decode_value(value_str: str):
    """Decode an encoded value string into a Python value."""
    if value_str.startswith('#'):
        # Integer: # followed by optionally signed decimal integer
        int_str = value_str[1:]
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: {value_str}")
    elif value_str.startswith('?'):
        # Boolean: ?true or ?false
        bool_str = value_str[1:]
        if bool_str == 'true':
            return True
        elif bool_str == 'false':
            return False
        else:
            raise ValueError(f"Unknown ? word: {value_str}")
    elif value_str.startswith('@'):
        # List: @ followed by items separated by |
        items_str = value_str[1:]
        if items_str == '':
            return []
        # Split by | but need to handle escaped |
        items = decode_list_items(items_str)
        return items
    else:
        # String: anything else
        return decode_string(value_str)


def decode_string(value_str: str):
    """Decode a string value, handling escapes."""
    # First, check if the string starts with #, ?, or @ and has an extra backtick
    # The spec says: "After escaping, a string value whose first character is #, ? or @ is written with one extra ` in front"
    # So when parsing, if we see a string that starts with `#`, `?`, or `@` and the first char is `, we need to handle it.
    # Actually, the spec says: "this is the only place where ` may precede #, ? or @"
    # So if the string starts with ` and the next char is #, ?, or @, we need to remove the ` and decode the rest.
    
    # Let's first unescape the string
    result = unescape_string(value_str)
    return result


def unescape_string(s: str) -> str:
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
                    raise ValueError(f"Unknown escape: `{next_char}")
            else:
                raise ValueError("Trailing backtick")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def decode_list_items(items_str: str) -> list:
    """Decode list items from the string after @."""
    # Split by | but handle escaped |
    items = []
    current_item = []
    i = 0
    while i < len(items_str):
        if items_str[i] == '`':
            if i + 1 < len(items_str):
                next_char = items_str[i + 1]
                if next_char == '|':
                    current_item.append('|')
                    i += 2
                elif next_char == '`':
                    current_item.append('`')
                    i += 2
                elif next_char == 'n':
                    current_item.append('\n')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: `{next_char}")
            else:
                raise ValueError("Trailing backtick")
        elif items_str[i] == '|':
            # End of item
            item_str = ''.join(current_item)
            # Unescape the item
            unescaped = unescape_string(item_str)
            items.append(unescaped)
            current_item = []
            i += 1
        else:
            current_item.append(items_str[i])
            i += 1
    
    # Don't forget the last item
    if current_item:
        item_str = ''.join(current_item)
        unescaped = unescape_string(item_str)
        items.append(unescaped)
    
    return items


def dump(records: list[dict]) -> str:
    """Dump a list of records into the custom format."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        parts.append(dump_record(record))
    
    return '~~\n'.join(parts)


def dump_record(record: dict) -> str:
    """Dump a single record."""
    lines = []
    for key, value in record.items():
        lines.append(dump_field(key, value))
    return '\n'.join(lines)


def dump_field(key: str, value) -> str:
    """Dump a single field."""
    value_str = encode_value(value)
    return f"{key} -> {value_str}"


def encode_value(value) -> str:
    """Encode a Python value into the custom format."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return f"?{'true' if value else 'false'}"
    elif isinstance(value, list):
        return encode_list(value)
    elif isinstance(value, str):
        return encode_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def encode_string(s: str) -> str:
    """Encode a string value."""
    # First, escape the string
    escaped = escape_string(s)
    
    # Check if the first character of the original string is #, ?, or @
    # If so, we need to add an extra backtick in front
    if s and s[0] in ('#', '?', '@'):
        return f"`{escaped}"
    return escaped


def escape_string(s: str) -> str:
    """Escape a string, handling backtick escapes."""
    result = []
    for char in s:
        if char == '`':
            result.append('``')
        elif char == '\n':
            result.append('`n')
        elif char == '|':
            result.append('`|')
        else:
            result.append(char)
    return ''.join(result)


def encode_list(lst: list) -> str:
    """Encode a list value."""
    if not lst:
        return "@"
    
    items = []
    for item in lst:
        # List items never get the extra backtick
        escaped = escape_string(item)
        items.append(escaped)
    
    return "@" + "|".join(items)
```