```python
import re
import math


def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by %% lines
    # We need to split on lines that are exactly "%%"
    lines = text.split('\n')
    
    # Group lines into records separated by "%%"
    records = []
    current_record = {}
    has_record = False
    
    for line in lines:
        if line == '%%':
            if has_record:
                records.append(current_record)
                current_record = {}
                has_record = False
        else:
            if line == '':
                # Empty line? The spec says each other line is one field.
                # But let's handle it: if we get an empty line, it might be part of the format.
                # Actually, looking at the spec: "Each other line is one field"
                # So empty lines should not appear in valid input, or they might be ignored?
                # Let's assume empty lines are not valid field lines.
                # But wait, the spec says "An empty text means no records"
                # Let's just skip empty lines or treat them as errors?
                # Actually, let's be careful: the split might produce empty strings.
                # Let's filter out empty lines that are not part of the record.
                # But actually, if there's an empty line in the middle, it's probably not a valid field.
                # Let's just process non-empty lines.
                continue
            has_record = True
            # Parse the field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, value_str = line.split(' -> ', 1)
            # Validate key: made of letters and _
            if not re.match(r'^[a-zA-Z_]+$', key):
                raise ValueError(f"Invalid key: {key}")
            value = _parse_value(value_str)
            current_record[key] = value
    
    if has_record:
        records.append(current_record)
    
    return records


def _parse_value(value_str: str):
    """Parse a single value string into a Python object."""
    if value_str.startswith('#'):
        # Integer
        int_str = value_str[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{value_str}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{value_str}")
    elif value_str.startswith('?'):
        # Boolean
        if value_str == '?on':
            return True
        elif value_str == '?off':
            return False
        else:
            raise ValueError(f"Unknown ? word: {value_str}")
    elif value_str.startswith('@'):
        # List
        rest = value_str[1:]
        if rest == '':
            return []
        items = _parse_list_items(rest)
        return items
    else:
        # String
        return _parse_string(value_str)


def _parse_list_items(rest: str) -> list[str]:
    """Parse the items inside a @ list."""
    # Items are separated by commas, but commas can be escaped with \,
    # We need to split by unescaped commas
    items = []
    current_item = []
    i = 0
    while i < len(rest):
        ch = rest[i]
        if ch == '\\' and i + 1 < len(rest):
            next_ch = rest[i + 1]
            if next_ch == ',':
                current_item.append(',')
                i += 2
            elif next_ch == '\\':
                current_item.append('\\')
                i += 2
            elif next_ch == 'n':
                current_item.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_ch}")
        elif ch == ',':
            items.append(''.join(current_item))
            current_item = []
            i += 1
        else:
            current_item.append(ch)
            i += 1
    items.append(''.join(current_item))
    return items


def _parse_string(value_str: str) -> str:
    """Parse a string value, handling escapes."""
    result = []
    i = 0
    while i < len(value_str):
        ch = value_str[i]
        if ch == '\\' and i + 1 < len(value_str):
            next_ch = value_str[i + 1]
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
    """Dump records into the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            value_str = _dump_value(value)
            field_lines.append(f"{key} -> {value_str}")
        parts.append('\n'.join(field_lines))
    
    return '%%\n'.join(parts)


def _dump_value(value):
    """Dump a Python value into the encoded string format."""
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


def _dump_list(items: list[str]) -> str:
    """Dump a list of strings into the @ format."""
    if not items:
        return '@'
    escaped_items = [_dump_list_item(item) for item in items]
    return '@' + ','.join(escaped_items)


def _dump_list_item(item: str) -> str:
    """Dump a single list item, handling escapes."""
    # In list items, we need to escape \ and , and \n
    result = []
    for ch in item:
        if ch == '\\':
            result.append('\\\\')
        elif ch == ',':
            result.append('\\,')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)


def _dump_string(value: str) -> str:
    """Dump a string value, handling escapes and special prefixes."""
    # First, escape the string
    escaped = _escape_string(value)
    
    # Check if the first character is #, ?, or @
    # If so, we need to add an extra \ in front
    if escaped and escaped[0] in ('#', '?', '@'):
        escaped = '\\' + escaped
    
    return escaped


def _escape_string(value: str) -> str:
    """Escape a string for output."""
    result = []
    for ch in value:
        if ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)
```