```python
import re
from typing import List, Dict, Union


def parse(text: str) -> List[Dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by %% separator
    # We need to handle the case where %% is on its own line
    # Records are separated by a line consisting exactly of %%
    lines = text.split('\n')
    
    # Group lines into records separated by '%%' lines
    records = []
    current_record = {}
    has_current_record = False
    
    for line in lines:
        if line == '%%':
            if has_current_record:
                records.append(current_record)
            current_record = {}
            has_current_record = False
        else:
            if line == '':
                # Empty line? The spec says each other line is one field.
                # But let's handle it gracefully - skip empty lines?
                # Actually, the spec says "Each other line is one field"
                # So empty lines might not occur, but let's be safe.
                continue
            # Parse field line: key=value
            if '=' not in line:
                raise ValueError(f"Field line without '=': {line}")
            eq_idx = line.index('=')
            key = line[:eq_idx]
            value_str = line[eq_idx + 1:]
            
            # Validate key: made of letters and _
            if not re.match(r'^[a-zA-Z_]+$', key):
                raise ValueError(f"Invalid key: {key}")
            
            # Parse value
            value = _parse_value(value_str)
            current_record[key] = value
            has_current_record = True
    
    # Don't forget the last record if there's no trailing %%
    if has_current_record:
        records.append(current_record)
    
    return records


def _parse_value(value_str: str):
    """Parse a value string into a Python value."""
    if not value_str:
        return ''
    
    if value_str.startswith('#'):
        # Integer: # followed by optionally signed decimal integer
        int_str = value_str[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{value_str}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{value_str}")
    
    if value_str.startswith('?'):
        # Boolean: ?true or ?false
        bool_str = value_str[1:]
        if bool_str == 'true':
            return True
        elif bool_str == 'false':
            return False
        else:
            raise ValueError(f"Unknown ? word: {value_str}")
    
    if value_str.startswith('@'):
        # List: @ followed by items separated by ;
        list_str = value_str[1:]
        if not list_str:
            return []
        # Split by ; but handle escaped ;
        items = _split_list_items(list_str)
        return items
    
    # String value
    return _unescape_string(value_str)


def _split_list_items(list_str: str):
    """Split list string by ; handling escaped ;"""
    items = []
    current = []
    i = 0
    while i < len(list_str):
        if list_str[i] == '\\' and i + 1 < len(list_str):
            # Escape sequence
            next_char = list_str[i + 1]
            if next_char == ';':
                current.append(';')
                i += 2
            elif next_char == '\\':
                current.append('\\')
                i += 2
            elif next_char == 'n':
                current.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape in list item: \\{next_char}")
        elif list_str[i] == ';':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(list_str[i])
            i += 1
    items.append(''.join(current))
    return items


def _unescape_string(s: str):
    """Unescape a string value."""
    result = []
    i = 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            next_char = s[i + 1]
            if next_char == '\\':
                result.append('\\')
                i += 2
            elif next_char == 'n':
                result.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_char}")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def dump(records: List[Dict]) -> str:
    """Dump records into the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        record_lines = []
        for key, value in record.items():
            value_str = _dump_value(value)
            record_lines.append(f"{key}={value_str}")
        parts.append('\n'.join(record_lines))
    
    return '%%\n'.join(parts)


def _dump_value(value):
    """Dump a Python value into the encoded string format."""
    if isinstance(value, int):
        return f"#{value}"
    
    if isinstance(value, bool):
        return f"?{'true' if value else 'false'}"
    
    if isinstance(value, list):
        return _dump_list(value)
    
    if isinstance(value, str):
        return _dump_string(value)
    
    raise ValueError(f"Unknown value type: {type(value)}")


def _dump_list(items: List[str]) -> str:
    """Dump a list of strings into the encoded format."""
    if not items:
        return "@"
    escaped_items = []
    for item in items:
        escaped_items.append(_escape_list_item(item))
    return "@" + ";".join(escaped_items)


def _escape_list_item(item: str) -> str:
    """Escape a list item for dumping."""
    result = []
    for ch in item:
        if ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        elif ch == ';':
            result.append('\\;')
        else:
            result.append(ch)
    return ''.join(result)


def _dump_string(s: str) -> str:
    """Dump a string value into the encoded format."""
    # First, escape the string
    escaped = _escape_string(s)
    
    # Check if the first character is #, ?, or @
    # If so, we need to add an extra \ in front
    if escaped and escaped[0] in ('#', '?', '@'):
        return '\\' + escaped
    return escaped


def _escape_string(s: str) -> str:
    """Escape a string for dumping."""
    result = []
    for ch in s:
        if ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)
```