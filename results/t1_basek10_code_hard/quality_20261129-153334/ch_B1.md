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
    
    # Group lines into records separated by %% lines
    records = []
    current_record = {}
    
    for line in lines:
        if line == '%%':
            if current_record or not records:  # Add current record if it has fields or if it's the first record
                records.append(current_record)
                current_record = {}
        else:
            # Parse field line: key=value
            if '=' not in line:
                raise ValueError(f"Field line without '=': {line}")
            eq_idx = line.index('=')
            key = line[:eq_idx]
            encoded_value = line[eq_idx + 1:]
            
            # Validate key (letters and _)
            if not re.match(r'^[a-zA-Z_]+$', key):
                raise ValueError(f"Invalid key: {key}")
            
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Handle trailing record (if text doesn't end with %%)
    if current_record or not records:
        records.append(current_record)
    
    return records


def _decode_value(encoded: str):
    """Decode an encoded value string into a Python value."""
    if encoded.startswith('#'):
        # Integer: # followed by optionally signed decimal integer
        int_str = encoded[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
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
        # List: @ followed by items separated by ;
        list_str = encoded[1:]
        if list_str == '':
            return []
        items = _decode_list_items(list_str)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _decode_list_items(s: str) -> List[str]:
    """Decode list items from the string after @, handling ; and escapes."""
    items = []
    current_item = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == '\\' and i + 1 < len(s):
            next_ch = s[i + 1]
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
                raise ValueError(f"Unknown escape in list item: \\{next_ch}")
        elif ch == ';':
            item_str = ''.join(current_item)
            if not item_str:
                raise ValueError("Empty list item")
            items.append(item_str)
            current_item = []
            i += 1
        else:
            current_item.append(ch)
            i += 1
    
    # Last item
    if current_item or s.endswith(';'):
        item_str = ''.join(current_item)
        if not item_str:
            raise ValueError("Empty list item")
        items.append(item_str)
    
    return items


def _decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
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
            elif next_ch in ('#', '?', '@'):
                # This is the extra \ before #, ?, @
                result.append(next_ch)
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_ch}")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def dump(records: List[Dict]) -> str:
    """Dump records into the canonical text format."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(f"{key}={encoded}")
        parts.append('\n'.join(field_lines))
    
    return '%%\n'.join(parts)


def _encode_value(value):
    """Encode a Python value into the canonical encoded string."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return "?true" if value else "?false"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and the extra \ before #, ?, @."""
    # First, escape backslashes and newlines
    escaped = []
    for ch in s:
        if ch == '\\':
            escaped.append('\\\\')
        elif ch == '\n':
            escaped.append('\\n')
        else:
            escaped.append(ch)
    
    result = ''.join(escaped)
    
    # Check if the first character is #, ?, or @
    if result and result[0] in ('#', '?', '@'):
        result = '\\' + result
    
    return result


def _encode_list(lst: List[str]) -> str:
    """Encode a list of strings."""
    if not lst:
        return "@"
    
    items = []
    for item in lst:
        # Encode each item: escape \, n, and ;
        escaped = []
        for ch in item:
            if ch == '\\':
                escaped.append('\\\\')
            elif ch == '\n':
                escaped.append('\\n')
            elif ch == ';':
                escaped.append('\\;')
            else:
                escaped.append(ch)
        items.append(''.join(escaped))
    
    return "@" + ";".join(items)
```