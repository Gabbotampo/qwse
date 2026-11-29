```python
import re
import math


def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by %% separator
    # We need to handle the case where %% is on its own line
    # Records are separated by a line consisting exactly of %%
    lines = text.split('\n')
    
    # Split into record blocks separated by lines that are exactly '%%'
    record_blocks = []
    current_block = []
    for line in lines:
        if line == '%%':
            if current_block:
                record_blocks.append(current_block)
                current_block = []
            # If there's a %% with nothing before it, we just skip it
        else:
            current_block.append(line)
    if current_block:
        record_blocks.append(current_block)
    
    records = []
    for block in record_blocks:
        record = {}
        for line in block:
            if '=' not in line:
                raise ValueError(f"Field line without '=': {line}")
            key, value_str = line.split('=', 1)
            # Validate key: letters and _
            if not re.match(r'^[a-zA-Z_]+$', key):
                raise ValueError(f"Invalid key: {key}")
            value = _parse_value(value_str)
            record[key] = value
        records.append(record)
    
    return records


def _parse_value(value_str: str):
    """Parse a single value string into a Python value."""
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
        bool_str = value_str[1:]
        if bool_str == 'true':
            return True
        elif bool_str == 'false':
            return False
        else:
            raise ValueError(f"Unknown ? word: ?{bool_str}")
    elif value_str.startswith('@'):
        # List
        list_str = value_str[1:]
        if list_str == '':
            return []
        items = _parse_list_items(list_str)
        return items
    else:
        # String
        return _parse_string(value_str)


def _parse_list_items(list_str: str) -> list:
    """Parse the items in a list (after the @)."""
    items = []
    current_item = []
    i = 0
    while i < len(list_str):
        ch = list_str[i]
        if ch == '\\':
            if i + 1 < len(list_str):
                next_ch = list_str[i + 1]
                if next_ch == ';':
                    current_item.append(';')
                    i += 2
                elif next_ch == '\\':
                    current_item.append('\\')
                    i += 2
                elif next_ch == 'n':
                    current_item.append('\n')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: \\{next_ch}")
            else:
                raise ValueError("Trailing backslash")
        elif ch == ';':
            item = ''.join(current_item)
            if not item:
                raise ValueError("Empty list item")
            items.append(item)
            current_item = []
            i += 1
        else:
            current_item.append(ch)
            i += 1
    # Last item
    item = ''.join(current_item)
    if not item:
        raise ValueError("Empty list item")
    items.append(item)
    return items


def _parse_string(value_str: str) -> str:
    """Parse a string value, handling escapes."""
    result = []
    i = 0
    while i < len(value_str):
        ch = value_str[i]
        if ch == '\\':
            if i + 1 < len(value_str):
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
                raise ValueError("Trailing backslash")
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
        parts.append(_dump_record(record))
    
    return '%%\n'.join(parts)


def _dump_record(record: dict) -> str:
    """Dump a single record."""
    lines = []
    for key, value in record.items():
        lines.append(f"{key}={_dump_value(value)}")
    return '\n'.join(lines)


def _dump_value(value):
    """Dump a Python value into the encoded format."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return f"?{'true' if value else 'false'}"
    elif isinstance(value, list):
        return _dump_list(value)
    elif isinstance(value, str):
        return _dump_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def _dump_list(items: list) -> str:
    """Dump a list into the encoded format."""
    if not items:
        return "@"
    item_strs = [_dump_list_item(item) for item in items]
    return "@" + ";".join(item_strs)


def _dump_list_item(item: str) -> str:
    """Dump a single list item."""
    # List items never get the extra \ before #, ?, @
    # But they do get escapes for \, ;, and newline
    result = []
    for ch in item:
        if ch == '\\':
            result.append('\\\\')
        elif ch == ';':
            result.append('\\;')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)


def _dump_string(value: str) -> str:
    """Dump a string value into the encoded format."""
    # First, check if the first character is #, ?, or @
    # If so, we need to add an extra \ in front
    # But we also need to escape \, ;, and newline in the string
    
    # First, escape the string
    escaped = _escape_string(value)
    
    # Now check if the first character of the original string is #, ?, or @
    if value and value[0] in ('#', '?', '@'):
        # Add extra \ in front
        return '\\' + escaped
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