```python
import re
import math


def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split by lines
    lines = text.split('\n')
    
    # Split into records by '~~' lines
    records = []
    current_record = {}
    current_keys = []
    
    for line in lines:
        if line == '~~':
            if current_record:
                records.append((current_keys, current_record))
                current_record = {}
                current_keys = []
        else:
            # Parse field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, value_str = line.split(' -> ', 1)
            # Validate key
            if not re.match(r'^[a-zA-Z_]+$', key):
                raise ValueError(f"Invalid key: {key}")
            # Parse value
            value = _parse_value(value_str)
            current_record[key] = value
            current_keys.append(key)
    
    # Don't forget the last record if text doesn't end with ~~
    if current_record:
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
    """Parse a single value string into a Python object."""
    if not value_str:
        return ""
    
    # Check for list: starts with @
    if value_str.startswith('@'):
        return _parse_list(value_str)
    
    # Check for integer: starts with #
    if value_str.startswith('#'):
        return _parse_int(value_str)
    
    # Check for boolean: starts with ?
    if value_str.startswith('?'):
        return _parse_bool(value_str)
    
    # Otherwise, it's a string
    return _parse_string(value_str)


def _parse_list(value_str: str):
    """Parse a list value starting with @."""
    # Remove the leading @
    rest = value_str[1:]
    
    # Split by ; but need to handle escaped ;
    items = _split_list_items(rest)
    
    # Parse each item
    result = []
    for item in items:
        # Each item is a string, possibly escaped
        parsed = _parse_string(item)
        result.append(parsed)
    
    return result


def _split_list_items(s: str):
    """Split a list string by ; handling escaped ;."""
    items = []
    current = []
    i = 0
    while i < len(s):
        if s[i] == '^':
            if i + 1 < len(s):
                next_char = s[i + 1]
                if next_char == ';':
                    current.append(';')
                    i += 2
                    continue
                elif next_char == 'n':
                    current.append('\n')
                    i += 2
                    continue
                elif next_char == '^':
                    current.append('^')
                    i += 2
                    continue
                else:
                    raise ValueError(f"Unknown escape: ^{next_char}")
            else:
                raise ValueError("Trailing escape character")
        elif s[i] == ';':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(s[i])
            i += 1
    items.append(''.join(current))
    return items


def _parse_string(value_str: str):
    """Parse a string value, handling escapes."""
    result = []
    i = 0
    while i < len(value_str):
        if value_str[i] == '^':
            if i + 1 < len(value_str):
                next_char = value_str[i + 1]
                if next_char == 'n':
                    result.append('\n')
                    i += 2
                    continue
                elif next_char == '^':
                    result.append('^')
                    i += 2
                    continue
                elif next_char == '#':
                    result.append('#')
                    i += 2
                    continue
                elif next_char == '?':
                    result.append('?')
                    i += 2
                    continue
                elif next_char == '@':
                    result.append('@')
                    i += 2
                    continue
                else:
                    raise ValueError(f"Unknown escape: ^{next_char}")
            else:
                raise ValueError("Trailing escape character")
        else:
            result.append(value_str[i])
            i += 1
    return ''.join(result)


def _parse_int(value_str: str):
    """Parse an integer value starting with #."""
    # Remove the leading #
    rest = value_str[1:]
    if not rest:
        raise ValueError("Empty integer")
    try:
        return int(rest)
    except ValueError:
        raise ValueError(f"Bad integer: {value_str}")


def _parse_bool(value_str: str):
    """Parse a boolean value starting with ?."""
    rest = value_str[1:]
    if rest == 'on':
        return True
    elif rest == 'off':
        return False
    else:
        raise ValueError(f"Unknown ? word: {value_str}")


def dump(records: list[dict]) -> str:
    """Dump records to the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        parts.append(_dump_record(record))
    
    return '~~\n'.join(parts)


def _dump_record(record: dict) -> str:
    """Dump a single record."""
    lines = []
    for key, value in record.items():
        lines.append(f"{key} -> {_dump_value(value)}")
    return '\n'.join(lines)


def _dump_value(value):
    """Dump a Python value to its encoded string representation."""
    if isinstance(value, bool):
        return '?on' if value else '?off'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _dump_list(value)
    elif isinstance(value, str):
        return _dump_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def _dump_list(value: list) -> str:
    """Dump a list to its encoded string representation."""
    items = [_dump_list_item(item) for item in value]
    return '@' + ';'.join(items)


def _dump_list_item(item: str) -> str:
    """Dump a list item (string) to its encoded string representation."""
    # Escape ^, ;, and newline
    result = []
    for ch in item:
        if ch == '^':
            result.append('^^')
        elif ch == ';':
            result.append('^;')
        elif ch == '\n':
            result.append('^n')
        else:
            result.append(ch)
    return ''.join(result)


def _dump_string(value: str) -> str:
    """Dump a string to its encoded string representation."""
    # First, escape ^, ;, and newline
    escaped = []
    for ch in value:
        if ch == '^':
            escaped.append('^^')
        elif ch == ';':
            escaped.append('^;')
        elif ch == '\n':
            escaped.append('^n')
        else:
            escaped.append(ch)
    escaped_str = ''.join(escaped)
    
    # Check if the first character is #, ?, or @
    if escaped_str and escaped_str[0] in ('#', '?', '@'):
        return '^' + escaped_str
    return escaped_str
```