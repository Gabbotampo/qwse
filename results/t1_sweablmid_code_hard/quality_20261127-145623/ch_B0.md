```python
import re
import math

def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by %% separator
    # We need to handle the case where %% is on its own line
    # The format says records are separated by a line consisting exactly of %%
    # So we split by lines, and %% lines are separators
    
    lines = text.split('\n')
    
    # Remove trailing empty line if present (but keep track)
    # Actually, let's process carefully
    
    # Split into record blocks separated by %% lines
    records = []
    current_record = {}
    record_lines = []
    
    for line in lines:
        if line == '%%':
            if record_lines:
                records.append(record_lines)
                record_lines = []
        else:
            record_lines.append(line)
    
    if record_lines:
        records.append(record_lines)
    
    result = []
    for record_lines in records:
        record = {}
        for line in record_lines:
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, value_str = line.split(' -> ', 1)
            value = parse_value(value_str)
            record[key] = value
        result.append(record)
    
    return result


def parse_value(value_str: str):
    """Parse a single value string into a Python object."""
    if value_str.startswith('#'):
        return parse_int(value_str)
    elif value_str.startswith('?'):
        return parse_bool(value_str)
    elif value_str.startswith('@'):
        return parse_list(value_str)
    else:
        return parse_string(value_str)


def parse_int(value_str: str):
    """Parse an integer value starting with #."""
    # # followed by an optionally signed decimal integer
    rest = value_str[1:]
    if not rest:
        raise ValueError(f"Bad integer: {value_str}")
    try:
        return int(rest)
    except ValueError:
        raise ValueError(f"Bad integer: {value_str}")


def parse_bool(value_str: str):
    """Parse a boolean value starting with ?."""
    if value_str == '?on':
        return True
    elif value_str == '?off':
        return False
    else:
        raise ValueError(f"Unknown ? word: {value_str}")


def parse_list(value_str: str):
    """Parse a list value starting with @."""
    rest = value_str[1:]
    if not rest:
        return []
    
    # Split by commas, but respect escapes
    items = split_list_items(rest)
    return items


def split_list_items(s: str):
    """Split a list string by commas, respecting escapes."""
    items = []
    current = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            next_c = s[i + 1]
            if next_c == ',':
                current.append(',')
                i += 2
            elif next_c == '\\':
                current.append('\\')
                i += 2
            elif next_c == 'n':
                current.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_c}")
        elif c == ',':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(c)
            i += 1
    items.append(''.join(current))
    return items


def parse_string(value_str: str):
    """Parse a string value, handling escapes."""
    result = []
    i = 0
    while i < len(value_str):
        c = value_str[i]
        if c == '\\' and i + 1 < len(value_str):
            next_c = value_str[i + 1]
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
    """Dump records into the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        parts.append(dump_record(record))
    
    return '%%\n'.join(parts)


def dump_record(record: dict) -> str:
    """Dump a single record."""
    lines = []
    for key, value in record.items():
        lines.append(f"{key} -> {dump_value(value)}")
    return '\n'.join(lines)


def dump_value(value):
    """Dump a Python value into the encoded format."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return "?on" if value else "?off"
    elif isinstance(value, list):
        return dump_list(value)
    else:
        return dump_string(value)


def dump_list(value: list) -> str:
    """Dump a list into the encoded format."""
    if not value:
        return "@"
    items = [dump_list_item(item) for item in value]
    return "@" + ",".join(items)


def dump_list_item(item: str) -> str:
    """Dump a list item, handling escapes."""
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


def dump_string(value: str) -> str:
    """Dump a string, handling escapes and special prefix characters."""
    # First, escape the string
    escaped = []
    for c in value:
        if c == '\\':
            escaped.append('\\\\')
        elif c == '\n':
            escaped.append('\\n')
        else:
            escaped.append(c)
    escaped_str = ''.join(escaped)
    
    # If the first character is #, ?, or @, add a backslash in front
    if escaped_str and escaped_str[0] in ('#', '?', '@'):
        escaped_str = '\\' + escaped_str
    
    return escaped_str
```