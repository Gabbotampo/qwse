```python
def parse(text: str) -> list[dict]:
    """Parse the custom record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by the record separator line
    # We need to split by lines that are exactly "%%"
    lines = text.split('\n')
    
    records = []
    current_record = {}
    
    for line in lines:
        if line == '%%':
            if current_record:
                records.append(current_record)
                current_record = {}
            # If we hit %% with no current_record, it's just a separator between empty records?
            # Actually, looking at the spec: "Records are separated by a line consisting exactly of %%"
            # An empty text means no records. So %% alone would mean... let's see.
            # If we have "%%\n%%", that's two separators with nothing between them.
            # I think we should just skip empty records.
            continue
        
        # Each other line is one field: key -> value
        if ' -> ' not in line:
            raise ValueError(f"Field line without ' -> ': {line}")
        
        key, encoded_value = line.split(' -> ', 1)
        
        # Validate key: made of letters and _
        if not key or not all(c.isalpha() or c == '_' for c in key):
            raise ValueError(f"Invalid key: {key}")
        
        value = _decode_value(encoded_value)
        current_record[key] = value
    
    # Don't forget the last record if text doesn't end with %%
    if current_record:
        records.append(current_record)
    
    return records


def _decode_value(encoded: str):
    """Decode an encoded value string into a Python value."""
    if encoded.startswith('#'):
        # # followed by an optionally signed decimal integer
        int_str = encoded[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
    elif encoded.startswith('?'):
        # ?on -> True, ?off -> False
        if encoded == '?on':
            return True
        elif encoded == '?off':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded}")
    elif encoded.startswith('@'):
        # @ followed by one or more items separated by , -> list of non-empty str; @ alone is the empty list
        if encoded == '@':
            return []
        items_str = encoded[1:]
        items = _decode_list_items(items_str)
        return items
    else:
        # Anything else -> str
        return _decode_string(encoded)


def _decode_list_items(items_str: str) -> list:
    """Decode the items inside a @ list, handling escapes and commas."""
    items = []
    current_item = []
    i = 0
    while i < len(items_str):
        c = items_str[i]
        if c == '\\':
            # Escape sequence
            if i + 1 >= len(items_str):
                raise ValueError("Trailing backslash in list item")
            next_c = items_str[i + 1]
            if next_c == ',':
                current_item.append(',')
                i += 2
            elif next_c == '\\':
                current_item.append('\\')
                i += 2
            elif next_c == 'n':
                current_item.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_c}")
        elif c == ',':
            # End of current item
            item_str = ''.join(current_item)
            if not item_str:
                raise ValueError("Empty string in list")
            items.append(item_str)
            current_item = []
            i += 1
        else:
            current_item.append(c)
            i += 1
    
    # Last item
    item_str = ''.join(current_item)
    if not item_str:
        raise ValueError("Empty string in list")
    items.append(item_str)
    
    return items


def _decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError("Trailing backslash in string")
            next_c = s[i + 1]
            if next_c == '\\':
                result.append('\\')
                i += 2
            elif next_c == 'n':
                result.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_c}")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump a list of records into the custom record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded_value = _encode_value(value)
            field_lines.append(f"{key} -> {encoded_value}")
        parts.append('\n'.join(field_lines))
    
    return '%%\n'.join(parts)


def _encode_value(value) -> str:
    """Encode a Python value into the custom format."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        # Note: bool is a subclass of int in Python, so check bool first
        return '?on' if value else '?off'
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unsupported type: {type(value)}")


def _encode_list(items: list) -> str:
    """Encode a list of strings into the @ format."""
    if not items:
        return '@'
    encoded_items = [_encode_list_item(item) for item in items]
    return '@' + ','.join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes and commas."""
    # We need to escape \, \, and \n in the item
    # But we do NOT add the extra \ before #, ?, @ for list items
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
    """Encode a string value, handling escapes and the extra \ before special chars."""
    # First, escape backslashes, commas (in strings? no, commas are only special in lists), and newlines
    # Wait, looking at the spec again:
    # "In strings and list items, \\ is a literal \ and \n is a newline. In list items \, is a literal ,."
    # So in strings, we only need to escape \ and \n. Commas are not special in strings.
    
    # But then: "After escaping, a string value whose first character is #, ? or @ is written with one extra \ in front"
    # So we first escape the string, then check if the first character of the original (or escaped?) string is #, ?, @
    
    # Let me re-read: "After escaping, a string value whose first character is #, ? or @ is written with one extra \ in front (the string #x is written \#x)"
    # I think this means: after we've done the escape processing, if the resulting string starts with #, ?, or @, we prepend a \.
    
    # But wait, if the original string is "#x", after escaping (no escapes needed), it's "#x", which starts with #, so we write "\#x".
    # If the original string is "\\#x", after escaping \\ to \, we get "\#x", which starts with \, not #, so we don't add extra \.
    
    # Hmm, but that seems odd. Let me re-read more carefully.
    
    # "After escaping, a string value whose first character is #, ? or @ is written with one extra \ in front"
    # I think "first character" refers to the first character of the *original* string value, not the escaped one.
    # Because if it were the escaped one, then a string like "\\#x" would have first char \ after escaping, so no extra \, but the original first char was \, not #, so that's consistent.
    # But a string like "#x" has first char #, so we add \, giving \#x. That's what the example says.
    
    # Let me just go with: check the first character of the original string, and if it's #, ?, or @, prepend \ to the escaped version.
    
    # Actually, I realize I'm going in circles. Let me just implement it as: escape the string, then if the original string's first char is #, ?, or @, prepend \ to the escaped result.
    
    # Escape the string
    escaped = []
    for c in s:
        if c == '\\':
            escaped.append('\\\\')
        elif c == '\n':
            escaped.append('\\n')
        else:
            escaped.append(c)
    escaped_str = ''.join(escaped)
    
    # Check if original string's first character is #, ?, or @
    if s and s[0] in ('#', '?', '@'):
        return '\\' + escaped_str
    else:
        return escaped_str
```