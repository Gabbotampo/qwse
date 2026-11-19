```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split by lines, but we need to handle the ~~ separator carefully.
    # The text may or may not end with a newline.
    # We split by lines first.
    lines = text.split('\n')
    
    # Remove trailing empty string if text ends with newline
    if lines and lines[-1] == '':
        lines = lines[:-1]
    
    # Split into record blocks separated by '~~'
    records = []
    current_record = {}
    
    for line in lines:
        if line == '~~':
            if current_record is not None:
                records.append(current_record)
                current_record = {}
        else:
            # Parse field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Don't forget the last record if text doesn't end with ~~
    if current_record is not None:
        records.append(current_record)
    
    return records


def _decode_value(encoded: str) -> object:
    """Decode an encoded value string into a Python object."""
    # Check for escape prefix: if the first char is backtick, remove it
    if encoded and encoded[0] == '`':
        encoded = encoded[1:]
    
    if encoded.startswith('#'):
        # Integer: # optionally signed decimal integer
        int_str = encoded[1:]
        if int_str == '':
            raise ValueError(f"Bad integer: #{encoded[1:]}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{int_str}")
    elif encoded.startswith('?'):
        # Boolean: ?true or ?false
        bool_str = encoded[1:]
        if bool_str == 'true':
            return True
        elif bool_str == 'false':
            return False
        else:
            raise ValueError(f"Unknown ? word: ?{bool_str}")
    elif encoded.startswith('@'):
        # List: @ items separated by |
        items_str = encoded[1:]
        if items_str == '':
            return []
        items = _decode_list_items(items_str)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _decode_list_items(items_str: str) -> list:
    """Decode the items inside a list (after removing the @ prefix)."""
    items = []
    current = []
    i = 0
    while i < len(items_str):
        ch = items_str[i]
        if ch == '`':
            # Escape: `` is literal `, `n is newline, `| is literal |
            if i + 1 < len(items_str):
                next_ch = items_str[i + 1]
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
            else:
                raise ValueError(f"Unknown escape: `{next_ch}")
        elif ch == '|':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    items.append(''.join(current))
    return items


def _decode_string(encoded: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(encoded):
        ch = encoded[i]
        if ch == '`':
            if i + 1 < len(encoded):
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
                raise ValueError(f"Unknown escape: `{next_ch}")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump records to the canonical text format."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        record_str = _dump_record(record)
        parts.append(record_str)
    
    return '~~\n'.join(parts)


def _dump_record(record: dict) -> str:
    """Dump a single record to a string."""
    lines = []
    for key, value in record.items():
        encoded = _encode_value(value)
        lines.append(f"{key} -> {encoded}")
    return '\n'.join(lines)


def _encode_value(value: object) -> str:
    """Encode a Python value to its canonical string representation."""
    if isinstance(value, bool):
        # Must check bool before int since bool is subclass of int
        return '?true' if value else '?false'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def _encode_list(items: list) -> str:
    """Encode a list to its canonical string representation."""
    if not items:
        return "@"
    encoded_items = [_encode_list_item(item) for item in items]
    return "@" + "|".join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes but no extra backtick for #, ?, @."""
    return _encode_string_raw(item)


def _encode_string(value: str) -> str:
    """Encode a string value, adding extra backtick if first char is #, ?, or @."""
    encoded = _encode_string_raw(value)
    # Check if the first character of the encoded string (before any backtick) is #, ?, or @
    # Actually, the rule is: after escaping, if the first character is #, ?, or @, add one extra backtick.
    # The encoded string may start with a backtick if the first char needed escaping.
    # Let's check the first character of the raw encoded string.
    if encoded and encoded[0] in ('#', '?', '@'):
        return '`' + encoded
    return encoded


def _encode_string_raw(value: str) -> str:
    """Encode a string value with escapes, without the extra backtick prefix."""
    result = []
    for ch in value:
        if ch == '`':
            result.append('``')
        elif ch == '\n':
            result.append('`n')
        elif ch == '|':
            result.append('`|')
        else:
            result.append(ch)
    return ''.join(result)
```