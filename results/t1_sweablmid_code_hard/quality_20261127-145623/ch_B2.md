```python
import re
import copy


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
            # If there's an empty block between %% lines, we skip it
        else:
            current_block.append(line)
    if current_block:
        record_blocks.append(current_block)
    
    records = []
    for block in record_blocks:
        record = {}
        for line in block:
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, value_str = line.split(' -> ', 1)
            value = _parse_value(value_str)
            record[key] = value
        records.append(record)
    
    return records


def _parse_value(value_str: str):
    """Parse a single value string into a Python object."""
    if value_str.startswith('#'):
        return _parse_int(value_str)
    elif value_str.startswith('?'):
        return _parse_bool(value_str)
    elif value_str.startswith('@'):
        return _parse_list(value_str)
    else:
        return _parse_string(value_str)


def _parse_int(value_str: str):
    """Parse an integer value like #3 or #-5."""
    # Remove the leading #
    num_str = value_str[1:]
    if not num_str:
        raise ValueError(f"Bad integer: {value_str}")
    try:
        return int(num_str)
    except ValueError:
        raise ValueError(f"Bad integer: {value_str}")


def _parse_bool(value_str: str):
    """Parse a boolean value like ?Y or ?N."""
    if value_str == '?Y':
        return True
    elif value_str == '?N':
        return False
    else:
        raise ValueError(f"Unknown ? word: {value_str}")


def _parse_list(value_str: str):
    """Parse a list value like @x,y or @."""
    if value_str == '@':
        return []
    # Remove the leading @
    items_str = value_str[1:]
    # Split by commas, but respect escapes
    items = _split_list_items(items_str)
    return items


def _split_list_items(items_str: str):
    """Split list items by commas, respecting escapes."""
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


def _parse_string(value_str: str):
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
        lines = []
        for key, value in record.items():
            value_str = _dump_value(value)
            lines.append(f"{key} -> {value_str}")
        parts.append('\n'.join(lines))
    
    return '%%\n'.join(parts)


def _dump_value(value):
    """Dump a Python value into the encoded string format."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return "?Y" if value else "?N"
    elif isinstance(value, list):
        return _dump_list(value)
    elif isinstance(value, str):
        return _dump_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def _dump_list(value):
    """Dump a list into the encoded list format."""
    if not value:
        return "@"
    items = [_dump_list_item(item) for item in value]
    return "@" + ",".join(items)


def _dump_list_item(item):
    """Dump a list item, handling escapes."""
    # List items never get the extra \ before #, ?, @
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


def _dump_string(value):
    """Dump a string, handling escapes and the extra \ before #, ?, @."""
    # First, escape the string
    escaped = []
    for ch in value:
        if ch == '\\':
            escaped.append('\\\\')
        elif ch == '\n':
            escaped.append('\\n')
        else:
            escaped.append(ch)
    escaped_str = ''.join(escaped)
    
    # If the first character of the original string is #, ?, or @,
    # we need to add an extra \ in front
    if value and value[0] in ('#', '?', '@'):
        escaped_str = '\\' + escaped_str
    
    return escaped_str
```