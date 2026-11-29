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
    
    # Filter out empty lines that might appear? No, the spec says no blank lines anywhere in dump output.
    # But parse should handle the input correctly. Let's split by %% lines.
    
    # Actually, let's process line by line, collecting records.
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
            has_record = True
            # Parse field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            idx = line.index(' -> ')
            key = line[:idx]
            encoded_value = line[idx + 4:]  # after ' -> '
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Don't forget the last record if text doesn't end with %%
    if has_record:
        records.append(current_record)
    
    return records


def _decode_value(encoded: str):
    """Decode an encoded value string to a Python value."""
    if encoded.startswith('#'):
        # Integer: # optionally signed decimal integer
        rest = encoded[1:]
        if rest == '':
            raise ValueError(f"Bad integer: #{encoded}")
        try:
            return int(rest)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded}")
    elif encoded.startswith('?'):
        # Boolean: ?on or ?off
        if encoded == '?on':
            return True
        elif encoded == '?off':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded}")
    elif encoded.startswith('@'):
        # List: @ items separated by comma
        rest = encoded[1:]
        if rest == '':
            return []
        items = _decode_list_items(rest)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _decode_list_items(rest: str) -> List[str]:
    """Decode list items from the part after @."""
    # Items are separated by commas, but commas can be escaped as \,
    # We need to split by unescaped commas.
    items = []
    current = []
    i = 0
    while i < len(rest):
        ch = rest[i]
        if ch == '\\' and i + 1 < len(rest):
            next_ch = rest[i + 1]
            if next_ch == ',':
                current.append(',')
                i += 2
            elif next_ch == 'n':
                current.append('\n')
                i += 2
            elif next_ch == '\\':
                current.append('\\')
                i += 2
            else:
                # Unknown escape
                raise ValueError(f"Unknown escape in list item: \\{next_ch}")
        elif ch == ',':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    items.append(''.join(current))
    return items


def _decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == '\\' and i + 1 < len(s):
            next_ch = s[i + 1]
            if next_ch == 'n':
                result.append('\n')
                i += 2
            elif next_ch == '\\':
                result.append('\\')
                i += 2
            else:
                raise ValueError(f"Unknown escape in string: \\{next_ch}")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def dump(records: List[Dict]) -> str:
    """Dump records to the canonical text format."""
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
    """Encode a Python value to the canonical string format."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return "?on" if value else "?off"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_list(items: List[str]) -> str:
    """Encode a list of strings to the @ format."""
    if not items:
        return "@"
    encoded_items = [_encode_list_item(item) for item in items]
    return "@" + ",".join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes."""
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


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and the extra backslash for #, ?, @."""
    # First, check if the first character is #, ?, or @
    # If so, we need to add an extra \ in front.
    # But wait, the spec says: "After escaping, a string value whose first character is #, ? or @ 
    # is written with one extra \ in front (the string #x is written \#x)"
    # So we first escape the string, then check if the first char of the escaped string is #, ?, or @.
    
    # Let's escape the string first.
    escaped = []
    for ch in s:
        if ch == '\\':
            escaped.append('\\\\')
        elif ch == '\n':
            escaped.append('\\n')
        else:
            escaped.append(ch)
    escaped_str = ''.join(escaped)
    
    # Check if the first character of the escaped string is #, ?, or @
    if escaped_str and escaped_str[0] in ('#', '?', '@'):
        return '\\' + escaped_str
    else:
        return escaped_str
```