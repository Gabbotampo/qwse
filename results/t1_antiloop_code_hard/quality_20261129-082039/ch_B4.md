```python
def parse(text: str) -> list[dict]:
    """Parse the custom record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by the record separator
    record_blocks = text.split('~~')
    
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
    
    return '~~\n'.join(parts)


def _decode_value(encoded: str):
    """Decode an encoded value string into a Python value."""
    if not encoded:
        return ""
    
    # Check for list: starts with @
    if encoded.startswith('@'):
        rest = encoded[1:]
        if rest == '':
            return []
        # Split by | but respect escapes
        items = _split_list_items(rest)
        return items
    
    # Check for integer: starts with #
    if encoded.startswith('#'):
        rest = encoded[1:]
        if rest == '':
            raise ValueError("Bad integer: empty after #")
        try:
            return int(rest)
        except ValueError:
            raise ValueError(f"Bad integer: {rest}")
    
    # Check for boolean: starts with ?
    if encoded.startswith('?'):
        rest = encoded[1:]
        if rest == 'true':
            return True
        elif rest == 'false':
            return False
        else:
            raise ValueError(f"Unknown ? word: {rest}")
    
    # Otherwise it's a string
    return _unescape_string(encoded)


def _encode_value(value):
    """Encode a Python value into the custom format."""
    if isinstance(value, bool):
        return '?true' if value else '?false'
    elif isinstance(value, int):
        return f'#{value}'
    elif isinstance(value, list):
        if not value:
            return '@'
        items = [_encode_list_item(item) for item in value]
        return '@' + '|'.join(items)
    elif isinstance(value, str):
        return _escape_string(value)
    else:
        raise ValueError(f"Unsupported type: {type(value)}")


def _encode_list_item(item):
    """Encode a list item (must be a non-empty string)."""
    if not isinstance(item, str):
        raise ValueError("List items must be strings")
    if not item:
        raise ValueError("List items must be non-empty")
    return _escape_string_for_list(item)


def _escape_string(s: str) -> str:
    """Escape a string value for encoding."""
    result = _escape_string_for_list(s)
    # After escaping, if the first character is #, ?, or @, add an extra backtick
    if result and result[0] in ('#', '?', '@'):
        result = '`' + result
    return result


def _escape_string_for_list(s: str) -> str:
    """Escape a string for use in a list item (no extra backtick for #, ?, @)."""
    result = []
    for ch in s:
        if ch == '`':
            result.append('``')
        elif ch == '\n':
            result.append('`n')
        elif ch == '|':
            result.append('`|')
        else:
            result.append(ch)
    return ''.join(result)


def _unescape_string(encoded: str) -> str:
    """Unescape an encoded string value."""
    result = []
    i = 0
    while i < len(encoded):
        ch = encoded[i]
        if ch == '`':
            if i + 1 >= len(encoded):
                raise ValueError("Trailing backtick")
            next_ch = encoded[i + 1]
            if next_ch == '`':
                result.append('`')
                i += 2
            elif next_ch == 'n':
                result.append('\n')
                i += 2
            elif next_ch == '|':
                result.append('|')
                i += 2
            else:
                raise ValueError(f"Unknown escape: `{next_ch}")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def _split_list_items(rest: str) -> list:
    """Split the rest of a list encoding by |, respecting escapes."""
    items = []
    current = []
    i = 0
    while i < len(rest):
        ch = rest[i]
        if ch == '`':
            if i + 1 >= len(rest):
                raise ValueError("Trailing backtick in list")
            next_ch = rest[i + 1]
            if next_ch == '`':
                current.append('`')
                i += 2
            elif next_ch == 'n':
                current.append('\n')
                i += 2
            elif next_ch == '|':
                current.append('|')
                i += 2
            else:
                raise ValueError(f"Unknown escape: `{next_ch}")
        elif ch == '|':
            item_str = _unescape_string(''.join(current))
            if not item_str:
                raise ValueError("Empty list item")
            items.append(item_str)
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    
    # Last item
    item_str = _unescape_string(''.join(current))
    if not item_str:
        raise ValueError("Empty list item")
    items.append(item_str)
    
    return items
```