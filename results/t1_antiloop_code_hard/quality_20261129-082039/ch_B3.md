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
            # Empty block between separators or trailing/leading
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
            encoded_value = _encode_value(value)
            lines.append(f"{key} -> {encoded_value}")
        parts.append('\n'.join(lines))
    
    return '~~'.join(parts)


def _decode_value(encoded: str):
    """Decode an encoded value string into a Python value."""
    if encoded.startswith('#'):
        # Integer
        int_str = encoded[1:]
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: {encoded}")
    elif encoded.startswith('?'):
        # Boolean
        if encoded == '?on':
            return True
        elif encoded == '?off':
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
        if s[i] == '^':
            if i + 1 >= len(s):
                raise ValueError("Trailing escape character")
            next_char = s[i + 1]
            if next_char == '^':
                result.append('^')
            elif next_char == 'n':
                result.append('\n')
            elif next_char == ';':
                result.append(';')
            else:
                raise ValueError(f"Unknown escape: ^{next_char}")
            i += 2
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _decode_list_items(s: str) -> list[str]:
    """Decode list items from the encoded string (after removing the leading @)."""
    items = []
    current_item = []
    i = 0
    while i < len(s):
        if s[i] == '^':
            if i + 1 >= len(s):
                raise ValueError("Trailing escape character")
            next_char = s[i + 1]
            if next_char == '^':
                current_item.append('^')
            elif next_char == 'n':
                current_item.append('\n')
            elif next_char == ';':
                current_item.append(';')
            else:
                raise ValueError(f"Unknown escape: ^{next_char}")
            i += 2
        elif s[i] == ';':
            item_str = ''.join(current_item)
            if not item_str:
                raise ValueError("Empty list item")
            items.append(item_str)
            current_item = []
            i += 1
        else:
            current_item.append(s[i])
            i += 1
    
    # Last item
    item_str = ''.join(current_item)
    if not item_str:
        raise ValueError("Empty list item")
    items.append(item_str)
    
    return items


def _encode_value(value) -> str:
    """Encode a Python value into the encoded string format."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return '?on' if value else '?off'
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unsupported type: {type(value)}")


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and special prefixes."""
    # First, escape special characters
    escaped = []
    for ch in s:
        if ch == '^':
            escaped.append('^^')
        elif ch == '\n':
            escaped.append('^n')
        elif ch == ';':
            escaped.append('^;')
        else:
            escaped.append(ch)
    escaped_str = ''.join(escaped)
    
    # Check if the first character of the original string is #, ?, or @
    # If so, we need to prepend a ^ to the escaped string
    if s and s[0] in ('#', '?', '@'):
        return f"^{escaped_str}"
    
    return escaped_str


def _encode_list(lst: list[str]) -> str:
    """Encode a list of strings into the @... format."""
    if not lst:
        return '@'
    
    items = []
    for item in lst:
        # List items never get the extra ^ prefix
        escaped = []
        for ch in item:
            if ch == '^':
                escaped.append('^^')
            elif ch == '\n':
                escaped.append('^n')
            elif ch == ';':
                escaped.append('^;')
            else:
                escaped.append(ch)
        items.append(''.join(escaped))
    
    return '@' + ';'.join(items)
```