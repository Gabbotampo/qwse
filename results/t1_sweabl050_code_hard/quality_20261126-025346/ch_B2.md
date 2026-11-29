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
    
    # Group lines into records separated by "%%" lines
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
                # Actually, the spec says "Each other line is one field", so empty lines shouldn't appear
                # except possibly at the end? Let's be careful.
                # If we have an empty line, it's not a valid field line.
                # But let's just skip empty lines or treat them as no-op?
                # The spec says "An empty text means no records". Let's assume empty lines are not valid fields.
                # Actually, looking at the format, fields are "key -> value". An empty line is not a field.
                # Let's raise an error or skip? Let's skip empty lines for now.
                continue
            has_record = True
            # Parse the field line
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            # Validate key
            if not re.match(r'^[a-zA-Z_]+$', key):
                raise ValueError(f"Invalid key: {key}")
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Don't forget the last record if there's no trailing %%
    if has_record:
        records.append(current_record)
    
    return records


def _decode_value(encoded: str):
    """Decode an encoded value string into a Python value."""
    if encoded.startswith('#'):
        # Integer
        int_str = encoded[1:]
        if int_str == '':
            raise ValueError(f"Bad integer: #{encoded}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded}")
    elif encoded == '?Y':
        return True
    elif encoded == '?N':
        return False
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


def _decode_list_items(rest: str) -> list[str]:
    """Decode list items from the rest of the @ value."""
    items = []
    current = []
    i = 0
    while i < len(rest):
        ch = rest[i]
        if ch == '\\':
            if i + 1 < len(rest):
                next_ch = rest[i + 1]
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
            else:
                raise ValueError("Trailing backslash")
        elif ch == ',':
            item = ''.join(current)
            if item == '':
                raise ValueError("Empty list item")
            items.append(item)
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    item = ''.join(current)
    if item == '':
        raise ValueError("Empty list item")
    items.append(item)
    return items


def _decode_string(encoded: str) -> str:
    """Decode a string value."""
    result = []
    i = 0
    while i < len(encoded):
        ch = encoded[i]
        if ch == '\\':
            if i + 1 < len(encoded):
                next_ch = encoded[i + 1]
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
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(f"{key} -> {encoded}")
        parts.append('\n'.join(field_lines))
    
    return '%%\n'.join(parts)


def _encode_value(value):
    """Encode a Python value into the encoded format."""
    if isinstance(value, bool):
        return '?Y' if value else '?N'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def _encode_list(items: list[str]) -> str:
    """Encode a list of strings."""
    if not items:
        return '@'
    encoded_items = [_encode_list_item(item) for item in items]
    return '@' + ','.join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item."""
    # Escape backslashes and commas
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
    """Encode a string value."""
    # First, escape backslashes, commas, and newlines
    result = []
    for ch in s:
        if ch == '\\':
            result.append('\\\\')
        elif ch == ',':
            result.append('\\,')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    escaped = ''.join(result)
    
    # Check if the first character of the original string is #, ?, or @
    # If so, we need to add an extra backslash in front
    if s and s[0] in ('#', '?', '@'):
        escaped = '\\' + escaped
    
    return escaped
```