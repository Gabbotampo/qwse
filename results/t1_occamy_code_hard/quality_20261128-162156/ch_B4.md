```python
def parse(text: str) -> list[dict]:
    """Parse a text in the given record format into a list of dicts."""
    records: list[dict] = []
    if text == "":
        return records
    
    # Split into field lines. Records are separated by lines that are exactly "~~".
    # We need to be careful: the separator line is exactly "~~" with no other content.
    # Each other line is a field: key -> value.
    lines = text.split("\n")
    
    current_record: dict = {}
    has_record = False
    
    for line in lines:
        if line == "~~":
            if has_record:
                records.append(current_record)
                current_record = {}
                has_record = False
            # If there's no current record (e.g., leading ~~), it's ambiguous.
            # But per spec, records are separated by ~~. A leading/trailing ~~ 
            # would be odd. Let's handle: if we get a ~~ with no current record,
            # that's an issue. Actually, let's think.
            # The spec says records are separated by ~~. So between two records there's ~~.
            # What about leading/trailing ~~? The example doesn't show them.
            # Let's be strict: a ~~ line must come between records or we treat carefully.
            # Actually, let's reconsider. If text starts with "~~", that would mean 
            # an empty first record? No. Let's just require that ~~ separates records.
            # If we encounter ~~ and there's no current record being built, raise error?
            # Hmm, but maybe trailing newline handling. Let's think about dump: dump writes
            # no trailing newline, no blank lines. So parse should handle the canonical form.
            # For robustness, let's say: a ~~ line ends the current record if one exists.
            # If no current record exists, it's an error (e.g., leading ~~ or consecutive ~~).
            if not has_record:
                raise ValueError("Unexpected ~~ separator with no current record")
            continue
        
        # This line is a field line.
        # But wait: what if the line is empty? The spec says no blank lines in canonical form.
        # An empty line would be a field line with no " -> ". That should raise ValueError.
        if not has_record:
            # Starting a new record with the first field line.
            has_record = True
        
        # Parse the field line: key -> value
        # The key is made of letters and _. The separator is exactly " -> ".
        # The value is everything after the first " -> ".
        idx = line.find(" -> ")
        if idx == -1:
            raise ValueError(f"Field line without ' -> ': {line!r}")
        key = line[:idx]
        value_str = line[idx + 4:]
        
        # Validate key: letters and _
        if not key:
            raise ValueError(f"Empty key in field line: {line!r}")
        for ch in key:
            if not (ch.isalpha() or ch == "_"):
                raise ValueError(f"Invalid key character {ch!r} in key {key!r}")
        
        value = _parse_value(value_str)
        current_record[key] = value
    
    if has_record:
        records.append(current_record)
    
    return records


def _parse_value(value_str: str):
    """Parse an encoded value string into a Python value."""
    if value_str.startswith("#"):
        # Integer
        return _parse_int(value_str)
    elif value_str.startswith("?"):
        # Boolean
        return _parse_bool(value_str)
    elif value_str.startswith("@"):
        # List
        return _parse_list(value_str)
    else:
        # String
        return _parse_string(value_str)


def _parse_int(value_str: str) -> int:
    """Parse an integer value like #3 or #-5."""
    # # followed by an optionally signed decimal integer
    rest = value_str[1:]
    if rest == "":
        raise ValueError(f"Bad integer: {value_str!r}")
    # Check for optional sign
    idx = 0
    if rest[0] in "+-":
        idx = 1
    if idx >= len(rest):
        raise ValueError(f"Bad integer: {value_str!r}")
    # The rest must be digits
    num_part = rest[idx:]
    if not num_part.isdigit():
        raise ValueError(f"Bad integer: {value_str!r}")
    if num_part == "":
        raise ValueError(f"Bad integer: {value_str!r}")
    # Handle leading zeros? The spec doesn't say. Let's just parse normally.
    # Actually, let's allow it but parse as int.
    try:
        return int(rest)
    except ValueError:
        raise ValueError(f"Bad integer: {value_str!r}")


def _parse_bool(value_str: str) -> bool:
    """Parse a boolean value like ?true or ?false."""
    if value_str == "?true":
        return True
    elif value_str == "?false":
        return False
    else:
        raise ValueError(f"Unknown ? word: {value_str!r}")


def _parse_list(value_str: str) -> list:
    """Parse a list value like @x|y or @."""
    rest = value_str[1:]
    if rest == "":
        return []
    # Split by | but | can be escaped as \|
    items = _split_list_items(rest)
    # Each item must be non-empty and a string
    result = []
    for item in items:
        if item == "":
            raise ValueError("List item must not be empty")
        # Items are strings (already unescaped)
        result.append(item)
    return result


def _split_list_items(s: str) -> list:
    """Split a list body by unescaped |."""
    items = []
    current = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "\\":
            # Escape
            if i + 1 >= len(s):
                raise ValueError(f"Trailing backslash in list: {s!r}")
            next_ch = s[i + 1]
            if next_ch == "|":
                current.append("|")
                i += 2
            elif next_ch == "\\":
                current.append("\\")
                i += 2
            else:
                raise ValueError(f"Unknown escape in list: {s!r}")
        elif ch == "|":
            items.append("".join(current))
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    items.append("".join(current))
    return items


def _parse_string(value_str: str) -> str:
    """Parse a string value with escapes."""
    result = []
    i = 0
    while i < len(value_str):
        ch = value_str[i]
        if ch == "\\":
            if i + 1 >= len(value_str):
                raise ValueError("Trailing backslash in string")
            next_ch = value_str[i + 1]
            if next_ch == "\\":
                result.append("\\")
                i += 2
            elif next_ch == "n":
                result.append("\n")
                i += 2
            else:
                raise ValueError(f"Unknown escape: {value_str[i:i+2]!r}")
        else:
            result.append(ch)
            i += 1
    return "".join(result)


def dump(records: list[dict]) -> str:
    """Dump a list of records into the canonical text format."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(f"{key} -> {encoded}")
        parts.append("\n".join(field_lines))
    
    return "\n~~\n".join(parts)


def _encode_value(value):
    """Encode a Python value into its canonical string representation."""
    if isinstance(value, int):
        # But careful: bool is subclass of int. Check bool first.
        if isinstance(value, bool):
            return "?true" if value else "?false"
        return f"#{value}"
    elif isinstance(value, bool):
        return "?true" if value else "?false"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unsupported value type: {type(value)}")


def _encode_list(value: list) -> str:
    """Encode a list into @... form."""
    if not value:
        return "@"
    items = []
    for item in value:
        if not isinstance(item, str):
            raise ValueError("List items must be strings")
        if item == "":
            raise ValueError("List items must not be empty")
        items.append(_encode_list_item(item))
    return "@" + "|".join(items)


def _encode_list_item(item: str) -> str:
    """Encode a list item, escaping | and \."""
    # In list items, \ becomes \\ and | becomes \|
    result = []
    for ch in item:
        if ch == "\\":
            result.append("\\\\")
        elif ch == "|":
            result.append("\\|")
        else:
            result.append(ch)
    return "".join(result)


def _encode_string(value: str) -> str:
    """Encode a string value. If it starts with #, ?, or @, prepend an extra backslash."""
    # First, escape the string for output: \ -> \\ and newline -> \n
    escaped = []
    for ch in value:
        if ch == "\\":
            escaped.append("\\\\")
        elif ch == "\n":
            escaped.append("\\n")
        else:
            escaped.append(ch)
    escaped_str = "".join(escaped)
    
    # If the original (unescaped) string's first character is #, ?, or @,
    # prepend an extra backslash.
    if value and value[0] in "#?@":
        return "\\" + escaped_str
    return escaped_str
```