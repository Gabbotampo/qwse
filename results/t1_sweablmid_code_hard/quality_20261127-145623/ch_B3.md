```python
import re
from typing import List, Dict, Any


def parse(text: str) -> List[Dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by record separator
    # Records are separated by lines consisting exactly of '~~'
    # We need to split the text into records based on '~~' lines
    
    lines = text.split('\n')
    records = []
    current_record = {}
    record_started = False
    
    for line in lines:
        if line == '~~':
            if record_started:
                records.append(current_record)
                current_record = {}
                record_started = False
        else:
            if line == '':
                # Empty line? The spec says no blank lines anywhere in dump output
                # But during parsing, we might encounter empty lines?
                # Actually, the spec says "Each other line is one field"
                # So empty lines might not occur in valid input
                # Let's skip empty lines or treat them as part of the record?
                # Looking at the spec: "puts no blank lines anywhere"
                # So empty lines shouldn't appear in valid dump output
                # But parse should handle them gracefully?
                # Let's skip empty lines
                continue
            record_started = True
            # Parse field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, value_str = line.split(' -> ', 1)
            value = parse_value(value_str)
            current_record[key] = value
    
    # Don't forget the last record if text doesn't end with ~~
    if record_started and current_record:
        records.append(current_record)
    
    return records


def parse_value(value_str: str) -> Any:
    """Parse a value string into a Python value."""
    if value_str.startswith('#'):
        # Integer: # followed by optionally signed decimal integer
        int_str = value_str[1:]
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: {value_str}")
    elif value_str.startswith('?'):
        # Boolean: ?on or ?off
        if value_str == '?on':
            return True
        elif value_str == '?off':
            return False
        else:
            raise ValueError(f"Unknown ? word: {value_str}")
    elif value_str.startswith('@'):
        # List: @ followed by items separated by ;
        if value_str == '@':
            return []
        items_str = value_str[1:]
        items = parse_list_items(items_str)
        return items
    else:
        # String: anything else
        return parse_string(value_str)


def parse_list_items(items_str: str) -> List[str]:
    """Parse list items from the string after @."""
    # Items are separated by ; but ; can be escaped as ^;
    items = []
    current_item = []
    i = 0
    while i < len(items_str):
        ch = items_str[i]
        if ch == '^':
            if i + 1 < len(items_str):
                next_ch = items_str[i + 1]
                if next_ch == ';':
                    current_item.append(';')
                    i += 2
                elif next_ch == 'n':
                    current_item.append('\n')
                    i += 2
                elif next_ch == '^':
                    current_item.append('^')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: ^{next_ch}")
            else:
                raise ValueError("Trailing escape in list items")
        elif ch == ';':
            # End of item
            items.append(''.join(current_item))
            current_item = []
            i += 1
        else:
            current_item.append(ch)
            i += 1
    # Last item
    items.append(''.join(current_item))
    return items


def parse_string(value_str: str) -> str:
    """Parse a string value, handling escapes."""
    result = []
    i = 0
    while i < len(value_str):
        ch = value_str[i]
        if ch == '^':
            if i + 1 < len(value_str):
                next_ch = value_str[i + 1]
                if next_ch == 'n':
                    result.append('\n')
                    i += 2
                elif next_ch == '^':
                    result.append('^')
                    i += 2
                elif next_ch == ';':
                    # In strings, ^; is also a literal ;
                    result.append(';')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: ^{next_ch}")
            else:
                raise ValueError("Trailing escape in string")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def dump(records: List[Dict]) -> str:
    """Dump records into the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            field_lines.append(f"{key} -> {dump_value(value)}")
        parts.append('\n'.join(field_lines))
    
    return '\n~~\n'.join(parts)


def dump_value(value: Any) -> str:
    """Dump a Python value into the encoded format."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return "?on" if value else "?off"
    elif isinstance(value, list):
        return dump_list(value)
    elif isinstance(value, str):
        return dump_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def dump_list(items: List[str]) -> str:
    """Dump a list of strings into the encoded format."""
    if not items:
        return "@"
    escaped_items = []
    for item in items:
        escaped_items.append(dump_list_item(item))
    return "@" + ";".join(escaped_items)


def dump_list_item(item: str) -> str:
    """Dump a single list item, handling escapes."""
    result = []
    for ch in item:
        if ch == '^':
            result.append('^^')
        elif ch == '\n':
            result.append('^n')
        elif ch == ';':
            result.append('^;')
        else:
            result.append(ch)
    return ''.join(result)


def dump_string(value: str) -> str:
    """Dump a string value, handling escapes and special prefix characters."""
    # First, escape the string
    escaped = []
    for ch in value:
        if ch == '^':
            escaped.append('^^')
        elif ch == '\n':
            escaped.append('^n')
        elif ch == ';':
            escaped.append('^;')
        else:
            escaped.append(ch)
    escaped_str = ''.join(escaped)
    
    # Check if the first character is #, ?, or @
    # If so, we need to add an extra ^ in front
    if escaped_str and escaped_str[0] in ('#', '?', '@'):
        return f"^{escaped_str}"
    return escaped_str
```