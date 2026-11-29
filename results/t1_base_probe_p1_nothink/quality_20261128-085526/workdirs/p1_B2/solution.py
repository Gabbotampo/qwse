def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split into lines, but we need to handle the --- separator carefully.
    # The spec says records are separated by a line consisting exactly of `---`.
    # Each other line is one field.
    
    lines = text.split('\n')
    
    # We need to group lines into records. A record is a sequence of field lines
    # separated by a line that is exactly "---".
    # An empty text means no records.
    # Let's collect field lines for each record.
    
    records = []
    current_record = {}
    has_record = False
    
    for line in lines:
        if line == '---':
            if has_record:
                records.append(current_record)
                current_record = {}
                has_record = False
        else:
            has_record = True
            # Parse the field line: key -> encoded_value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            idx = line.index(' -> ')
            key = line[:idx]
            encoded_value = line[idx + 4:]  # after ' -> '
            value = _decode_value(encoded_value)
            current_record[key] = value
    
    # Don't forget the last record if the text doesn't end with ---
    if has_record:
        records.append(current_record)
    
    return records


def _decode_value(encoded: str) -> object:
    """Decode an encoded value string into a Python object."""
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
        # Boolean: ?on or ?off
        if encoded == '?on':
            return True
        elif encoded == '?off':
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded}")
    elif encoded.startswith('@'):
        # List: @ followed by comma-separated items
        items_str = encoded[1:]
        if items_str == '':
            return []
        items = _decode_list_items(items_str)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _decode_list_items(items_str: str) -> list:
    """Decode the items inside a list (after the @)."""
    items = []
    current_item = []
    i = 0
    while i < len(items_str):
        ch = items_str[i]
        if ch == '`':
            # Escape character
            if i + 1 < len(items_str):
                next_ch = items_str[i + 1]
                if next_ch == '`':
                    current_item.append('`')
                    i += 2
                elif next_ch == 'n':
                    current_item.append('\n')
                    i += 2
                elif next_ch == ',':
                    current_item.append(',')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: ` {next_ch}")
            else:
                raise ValueError("Trailing backtick in list items")
        elif ch == ',':
            # Check if this comma is escaped or not
            # Actually, in list items, `,` is a literal comma (escaped).
            # But unescaped commas separate items.
            # Wait, the spec says: In list items `,` is a literal `,`.
            # So commas in list items are escaped with backtick.
            # Unescaped commas separate items.
            # Let me re-read: "In list items `,` is a literal `,`."
            # This means that when we see `,` (backtick-comma-backtick), it's a literal comma in the item.
            # But what about unescaped commas? They separate items.
            # Actually, looking at the escape rules: `,` is a literal comma. So in the raw text,
            # a comma that is part of an item is escaped as `,`. An unescaped comma separates items.
            # Let me verify with the example: @x,y -> items are "x" and "y". The comma is unescaped.
            # So we split on unescaped commas.
            items.append(''.join(current_item))
            current_item = []
            i += 1
        else:
            current_item.append(ch)
            i += 1
    items.append(''.join(current_item))
    return items


def _decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == '`':
            if i + 1 < len(s):
                next_ch = s[i + 1]
                if next_ch == '`':
                    result.append('`')
                    i += 2
                elif next_ch == 'n':
                    result.append('\n')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: ` {next_ch}")
            else:
                raise ValueError("Trailing backtick in string")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump records to the canonical text format."""
    if not records:
        return ""
    
    parts = []
    for i, record in enumerate(records):
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(f"{key} -> {encoded}")
        parts.append('\n'.join(field_lines))
    
    return '---\n'.join(parts)


def _encode_value(value: object) -> str:
    """Encode a Python value to its canonical string representation."""
    if isinstance(value, bool):
        # Must check bool before int since bool is a subclass of int
        return '?on' if value else '?off'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def _encode_list(items: list) -> str:
    """Encode a list of strings to its canonical representation."""
    if not items:
        return "@"
    encoded_items = [_encode_list_item(item) for item in items]
    return "@" + ",".join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes but no extra backtick for #, ?, @."""
    # List items never get the extra backtick that strings get for #, ?, @.
    # So we just escape backticks, newlines, and commas.
    result = []
    for ch in item:
        if ch == '`':
            result.append('`')
        elif ch == '\n':
            result.append('`n')
        elif ch == ',':
            result.append('`,')
        else:
            result.append(ch)
    return ''.join(result)


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and the extra backtick for #, ?, @."""
    # First, check if the first character is #, ?, or @
    # If so, we need to add an extra backtick in front.
    needs_extra_backtick = len(s) > 0 and s[0] in ('#', '?', '@')
    
    # Encode the string content
    encoded_content = _encode_string_content(s)
    
    if needs_extra_backtick:
        return f"`{encoded_content}"
    else:
        return encoded_content


def _encode_string_content(s: str) -> str:
    """Encode the content of a string, handling escapes."""
    result = []
    for ch in s:
        if ch == '`':
            result.append('``')
        elif ch == '\n':
            result.append('`n')
        else:
            result.append(ch)
    return ''.join(result)
