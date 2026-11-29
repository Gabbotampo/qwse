def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split into lines, preserving empty lines if any (though spec says no blank lines)
    lines = text.split('\n')
    
    # Split records by lines that are exactly "~~"
    records = []
    current_record = {}
    current_keys = []
    
    for line in lines:
        if line == '~~':
            if current_record or current_keys:
                records.append((current_keys, current_record))
                current_record = {}
                current_keys = []
        else:
            # Parse field line: key=value
            eq_idx = line.find('=')
            if eq_idx == -1:
                raise ValueError(f"Field line without '=': {line}")
            key = line[:eq_idx]
            value_str = line[eq_idx + 1:]
            value = _parse_value(value_str)
            current_record[key] = value
            current_keys.append(key)
    
    # Don't forget the last record if text doesn't end with ~~
    if current_record or current_keys:
        records.append((current_keys, current_record))
    
    # Convert to list of dicts preserving key order
    result = []
    for keys, record in records:
        ordered = {}
        for k in keys:
            ordered[k] = record[k]
        result.append(ordered)
    
    return result


def _parse_value(value_str: str):
    """Parse an encoded value string into a Python value."""
    if not value_str:
        return ""
    
    first_char = value_str[0]
    
    if first_char == '#':
        # Integer: # optionally signed decimal integer
        int_str = value_str[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{value_str[1:]}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{value_str[1:]}")
    
    elif first_char == '?':
        # Boolean: ?on or ?off
        if value_str == '?on':
            return True
        elif value_str == '?off':
            return False
        else:
            raise ValueError(f"Unknown ? word: {value_str}")
    
    elif first_char == '@':
        # List: @ item1|item2|... or @ alone for empty list
        rest = value_str[1:]
        if rest == '':
            return []
        # Split by | but respect escapes
        items = _split_list_items(rest)
        return items
    
    else:
        # String: apply escapes
        return _unescape_string(value_str)


def _unescape_string(s: str) -> str:
    """Unescape a string value, handling ^^, ^n, and ^| in list items context."""
    result = []
    i = 0
    while i < len(s):
        if s[i] == '^' and i + 1 < len(s):
            next_char = s[i + 1]
            if next_char == '^':
                result.append('^')
                i += 2
            elif next_char == 'n':
                result.append('\n')
                i += 2
            elif next_char == '|':
                result.append('|')
                i += 2
            else:
                raise ValueError(f"Unknown escape: ^{next_char}")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _split_list_items(s: str) -> list:
    """Split a list string by |, respecting ^| escapes."""
    items = []
    current = []
    i = 0
    while i < len(s):
        if s[i] == '^' and i + 1 < len(s) and s[i + 1] == '|':
            current.append('|')
            i += 2
        elif s[i] == '|':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(s[i])
            i += 1
    items.append(''.join(current))
    return items


def _escape_string(s: str, is_list_item: bool = False) -> str:
    """Escape a string value for dump format."""
    result = []
    for ch in s:
        if ch == '^':
            result.append('^^')
        elif ch == '\n':
            result.append('^n')
        elif ch == '|' and not is_list_item:
            # In list items, | is literal unless escaped, but we escape it
            # Actually, in list items, ^| is literal |, so we need to escape | in list items too
            result.append('^|')
        elif ch == '|':
            result.append('^|')
        else:
            result.append(ch)
    return ''.join(result)


def _escape_value_for_dump(value, is_list_item: bool = False) -> str:
    """Escape a Python value to its encoded string representation."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return "?on" if value else "?off"
    elif isinstance(value, list):
        if not value:
            return "@"
        items = []
        for item in value:
            escaped = _escape_string(str(item), is_list_item=True)
            items.append(escaped)
        return "@" + "|".join(items)
    else:
        # String value
        escaped = _escape_string(str(value), is_list_item=is_list_item)
        # Check if first char is #, ?, or @ and not a list item
        if not is_list_item and escaped and escaped[0] in ('#', '?', '@'):
            return "^" + escaped
        return escaped


def dump(records: list[dict]) -> str:
    """Dump a list of records to the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        fields = []
        for key, value in record.items():
            encoded_value = _escape_value_for_dump(value, is_list_item=False)
            fields.append(f"{key}={encoded_value}")
        parts.append("\n".join(fields))
    
    return "~~\n".join(parts)
