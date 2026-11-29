```python
def parse(text: str) -> list[dict]:
    """Parse the custom record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by the record separator
    record_blocks = text.split('%%')
    
    records = []
    for block in record_blocks:
        if not block.strip():
            # Empty block between separators or at ends - skip
            continue
        
        # Split block into lines
        lines = block.split('\n')
        record = {}
        for line in lines:
            if not line:
                continue
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            record[key] = value
        
        records.append(record)
    
    return records


def dump(records: list[dict]) -> str:
    """Dump a list of records into the custom record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            lines.append(f"{key} -> {encoded}")
        parts.append('\n'.join(lines))
    
    return '%%\n'.join(parts)


def _decode_value(encoded: str):
    """Decode an encoded value string into a Python value."""
    if not encoded:
        return ""
    
    if encoded.startswith('#'):
        # Integer
        int_str = encoded[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{encoded}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded}")
    
    if encoded.startswith('?'):
        # Boolean
        if encoded == '?Y':
            return True
        elif encoded == '?N':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded}")
    
    if encoded.startswith('@'):
        # List
        rest = encoded[1:]
        if not rest:
            return []
        items = _decode_list_items(rest)
        return items
    
    # Plain string
    return _decode_string(encoded)


def _decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(s):
        if s[i] == '\\':
            if i + 1 >= len(s):
                raise ValueError(f"Trailing backslash in string")
            next_char = s[i + 1]
            if next_char == '\\':
                result.append('\\')
            elif next_char == 'n':
                result.append('\n')
            elif next_char == ',':
                result.append(',')
            else:
                raise ValueError(f"Unknown escape: \\{next_char}")
            i += 2
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _decode_list_items(rest: str) -> list[str]:
    """Decode the items inside a @list, handling escapes and commas."""
    items = []
    current = []
    i = 0
    while i < len(rest):
        if rest[i] == '\\':
            if i + 1 >= len(rest):
                raise ValueError(f"Trailing backslash in list item")
            next_char = rest[i + 1]
            if next_char == '\\':
                current.append('\\')
            elif next_char == 'n':
                current.append('\n')
            elif next_char == ',':
                current.append(',')
            else:
                raise ValueError(f"Unknown escape: \\{next_char}")
            i += 2
        elif rest[i] == ',':
            # End of current item
            item_str = ''.join(current)
            if not item_str:
                raise ValueError("Empty string in list")
            items.append(item_str)
            current = []
            i += 1
        else:
            current.append(rest[i])
            i += 1
    
    # Last item
    item_str = ''.join(current)
    if not item_str:
        raise ValueError("Empty string in list")
    items.append(item_str)
    
    return items


def _encode_value(value) -> str:
    """Encode a Python value into the custom format."""
    if isinstance(value, int):
        return f"#{value}"
    
    if isinstance(value, bool):
        return '?Y' if value else '?N'
    
    if isinstance(value, list):
        if not value:
            return '@'
        items = [_encode_list_item(item) for item in value]
        return '@' + ','.join(items)
    
    if isinstance(value, str):
        return _encode_string(value)
    
    raise ValueError(f"Unsupported type: {type(value)}")


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes."""
    result = []
    for ch in s:
        if ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    encoded = ''.join(result)
    
    # If the first character of the decoded string is #, ?, or @,
    # we need to escape it with a backslash in the encoded form
    if encoded and encoded[0] in ('#', '?', '@'):
        encoded = '\\' + encoded
    
    return encoded


def _encode_list_item(item: str) -> str:
    """Encode a list item, handling escapes and commas."""
    result = []
    for ch in item:
        if ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        elif ch == ',':
            result.append('\\,')
        else:
            result.append(ch)
    return ''.join(result)
```