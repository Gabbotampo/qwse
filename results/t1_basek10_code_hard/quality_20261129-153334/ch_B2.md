```python
import re
from typing import List, Dict


def parse(text: str) -> List[Dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by %% lines
    # We need to handle the case where %% is on its own line
    lines = text.split('\n')
    
    # Filter out empty lines? No, the spec says no blank lines anywhere in dump output.
    # But parse should handle the input correctly.
    # Records are separated by a line consisting exactly of %%
    
    records = []
    current_record = {}
    
    for line in lines:
        if line == '%%':
            if current_record:
                records.append(current_record)
                current_record = {}
        elif line == '' and not current_record and not records:
            # Empty line at start or end? The spec says no blank lines in dump output.
            # But let's be safe. If we have no current record and no records yet, skip.
            # Actually, let's just process all lines.
            pass
        else:
            # Parse field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Don't forget the last record if it doesn't end with %%
    if current_record:
        records.append(current_record)
    
    return records


def _decode_value(encoded_value: str):
    """Decode an encoded value string to a Python value."""
    if encoded_value == '@':
        return []
    
    if encoded_value.startswith('@'):
        # List of items
        items = _decode_list_items(encoded_value[1:])
        return items
    
    if encoded_value.startswith('#'):
        # Integer
        int_str = encoded_value[1:]
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: {encoded_value}")
    
    if encoded_value.startswith('?'):
        # Boolean
        if encoded_value == '?Y':
            return True
        elif encoded_value == '?N':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded_value}")
    
    # String
    return _decode_string(encoded_value)


def _decode_list_items(items_str: str) -> List[str]:
    """Decode the items inside a list (after the @)."""
    if not items_str:
        return []
    
    items = []
    current_item = []
    i = 0
    while i < len(items_str):
        ch = items_str[i]
        if ch == '\\':
            if i + 1 < len(items_str):
                next_ch = items_str[i + 1]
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
                    raise ValueError(f"Unknown escape in list item: \\{next_ch}")
            else:
                raise ValueError("Trailing backslash in list item")
        elif ch == ',':
            items.append(''.join(current_item))
            current_item = []
            i += 1
        else:
            current_item.append(ch)
            i += 1
    
    if current_item:
        items.append(''.join(current_item))
    
    return items


def _decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == '\\':
            if i + 1 < len(s):
                next_ch = s[i + 1]
                if next_ch == '\\':
                    result.append('\\')
                    i += 2
                elif next_ch == 'n':
                    result.append('\n')
                    i += 2
                elif next_ch in ('#', '?', '@'):
                    # This is the extra \ before special chars
                    result.append(next_ch)
                    i += 2
                else:
                    raise ValueError(f"Unknown escape in string: \\{next_ch}")
            else:
                raise ValueError("Trailing backslash in string")
        else:
            result.append(ch)
            i += 1
    
    return ''.join(result)


def dump(records: List[Dict]) -> str:
    """Dump a list of records to the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded_value = _encode_value(value)
            field_lines.append(f"{key} -> {encoded_value}")
        parts.append('\n'.join(field_lines))
    
    return '%%\n'.join(parts)


def _encode_value(value):
    """Encode a Python value to the encoded value string."""
    if isinstance(value, bool):
        return '?Y' if value else '?N'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_list(items: List[str]) -> str:
    """Encode a list of strings."""
    if not items:
        return '@'
    
    encoded_items = [_encode_list_item(item) for item in items]
    return '@' + ','.join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes but no extra \ before special chars."""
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


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and extra \ before special chars."""
    # First, check if the first character is #, ?, or @
    # If so, we need to add an extra \ in front
    needs_extra_backslash = len(s) > 0 and s[0] in ('#', '?', '@')
    
    result = []
    if needs_extra_backslash:
        result.append('\\')
    
    for ch in s:
        if ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        elif ch in ('#', '?', '@') and ch == s[0] and needs_extra_backslash:
            # The first char already has the extra \, so we just write it
            result.append(ch)
        else:
            result.append(ch)
    
    return ''.join(result)
```