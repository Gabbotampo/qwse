def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split into lines, but we need to handle the ~~ separator carefully
    # The text may or may not end with a newline
    lines = text.split('\n')
    
    # Remove trailing empty line if present (from trailing newline)
    if lines and lines[-1] == '':
        lines = lines[:-1]
    
    # Split into record blocks separated by '~~'
    records = []
    current_record = {}
    current_keys = []
    
    for line in lines:
        if line == '~~':
            if current_record is not None:
                records.append((current_keys, current_record))
                current_record = {}
                current_keys = []
        else:
            # Parse field line: key=value
            eq_pos = line.find('=')
            if eq_pos == -1:
                raise ValueError(f"Field line without '=': {line}")
            key = line[:eq_pos]
            value_str = line[eq_pos+1:]
            
            # Parse the value string
            value = _parse_value(value_str)
            current_record[key] = value
            current_keys.append(key)
    
    # Don't forget the last record if there was one
    if current_record is not None:
        records.append((current_keys, current_record))
    
    # Convert to list of dicts preserving key order
    result = []
    for keys, record in records:
        d = {}
        for k in keys:
            d[k] = record[k]
        result.append(d)
    
    return result


def _parse_value(value_str: str):
    """Parse a value string into a Python value."""
    if not value_str:
        return ''
    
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
        # List: @item1|item2|... or @ for empty list
        rest = value_str[1:]
        if rest == '':
            return []
        # Split by | but respect escapes
        items = _split_list_items(rest)
        return items
    
    else:
        # String: unescape the value
        return _unescape_string(value_str)


def _split_list_items(s: str) -> list[str]:
    """Split a list string by |, respecting \\| escapes."""
    items = []
    current = []
    i = 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            current.append(s[i])
            current.append(s[i+1])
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


def _unescape_string(s: str) -> str:
    """Unescape a string value, handling \\ and \n."""
    result = []
    i = 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            next_char = s[i+1]
            if next_char == '\\':
                result.append('\\')
                i += 2
            elif next_char == 'n':
                result.append('\n')
                i += 2
            elif next_char in ('#', '?', '@'):
                # This is the extra \ that was added for #, ?, @
                result.append(next_char)
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_char}")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump records to the canonical text format."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            value_str = _dump_value(value)
            field_lines.append(f"{key}={value_str}")
        parts.append('\n'.join(field_lines))
    
    return '~~\n'.join(parts)


def _dump_value(value) -> str:
    """Dump a Python value to its encoded string representation."""
    if isinstance(value, bool):
        # Must check bool before int since bool is subclass of int
        return '?on' if value else '?off'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _dump_list(value)
    elif isinstance(value, str):
        return _dump_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _dump_string(s: str) -> str:
    """Dump a string value, escaping \\, \n, and adding extra \ before #, ?, @ if needed."""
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
    
    # Check if the first character of the original string is #, ?, or @
    # If so, we need to add an extra \ in front
    if s and s[0] in ('#', '?', '@'):
        result = '\\' + result
    
    return result


def _dump_list(lst: list) -> str:
    """Dump a list value."""
    if not lst:
        return '@'
    
    items = []
    for item in lst:
        if not isinstance(item, str):
            raise ValueError(f"List items must be strings: {item}")
        # For list items, we escape \\ and \n but NOT the extra \ for #, ?, @
        escaped = []
        for ch in item:
            if ch == '\\':
                escaped.append('\\\\')
            elif ch == '\n':
                escaped.append('\\n')
            elif ch == '|':
                escaped.append('\\|')
            else:
                escaped.append(ch)
        items.append(''.join(escaped))
    
    return '@' + '|'.join(items)
