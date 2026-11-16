```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split by %% lines
    # We need to handle the case where %% is on its own line
    lines = text.split('\n')
    
    # Group lines into records separated by %% lines
    records = []
    current_record = {}
    current_keys = []
    
    for line in lines:
        if line == '%%':
            if current_record or current_keys:
                records.append((current_keys, current_record))
                current_record = {}
                current_keys = []
        else:
            # Parse field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            idx = line.index(' -> ')
            key = line[:idx]
            value_str = line[idx + 4:]
            value = _parse_value(value_str)
            current_record[key] = value
            current_keys.append(key)
    
    # Don't forget the last record if text doesn't end with %%
    if current_record or current_keys:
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
    if value_str.startswith('#'):
        # Integer: # optionally signed decimal integer
        int_str = value_str[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{value_str}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{value_str}")
    elif value_str.startswith('?'):
        # Boolean: ?on or ?off
        if value_str == '?on':
            return True
        elif value_str == '?off':
            return False
        else:
            raise ValueError(f"Unknown ? word: {value_str}")
    elif value_str.startswith('@'):
        # List: @ followed by comma-separated items
        items_str = value_str[1:]
        if items_str == '':
            return []
        items = _parse_list_items(items_str)
        return items
    else:
        # String: unescape the value
        return _unescape_string(value_str)


def _parse_list_items(items_str: str) -> list:
    """Parse comma-separated list items, handling escapes."""
    items = []
    current = []
    i = 0
    while i < len(items_str):
        ch = items_str[i]
        if ch == '\\' and i + 1 < len(items_str):
            next_ch = items_str[i + 1]
            if next_ch == ',':
                current.append(',')
                i += 2
            elif next_ch == '\\':
                current.append('\\')
                i += 2
            elif next_ch == 'n':
                current.append('\n')
                i += 2
            else:
                # Unknown escape
                raise ValueError(f"Unknown escape: \\{next_ch}")
        elif ch == ',':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    items.append(''.join(current))
    return items


def _unescape_string(s: str) -> str:
    """Unescape a string value."""
    result = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == '\\' and i + 1 < len(s):
            next_ch = s[i + 1]
            if next_ch == '\\':
                result.append('\\')
                i += 2
            elif next_ch == 'n':
                result.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_ch}")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump records to the canonical format string."""
    if not records:
        return ""
    
    parts = []
    for i, record in enumerate(records):
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(f"{key} -> {encoded}")
        parts.append('\n'.join(field_lines))
    
    return '%%\n'.join(parts)


def _encode_value(value):
    """Encode a Python value to its canonical string representation."""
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
    """Encode a string value, adding extra backslash if it starts with #, ?, or @."""
    # First, escape the string for internal representation
    escaped = _escape_string(s)
    # Check if the first character of the original string is #, ?, or @
    if s and s[0] in ('#', '?', '@'):
        return '\\' + escaped
    return escaped


def _escape_string(s: str) -> str:
    """Escape backslashes and newlines in a string."""
    result = []
    for ch in s:
        if ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)


def _encode_list(lst: list) -> str:
    """Encode a list of strings to its canonical representation."""
    if not lst:
        return '@'
    items = []
    for item in lst:
        # List items never get the extra backslash for #, ?, @
        escaped = _escape_string(item)
        items.append(escaped)
    return '@' + ','.join(items)
```