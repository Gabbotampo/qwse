```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split by %% lines
    lines = text.split('\n')
    # We need to handle the %% separator which is a line consisting exactly of %%
    # Let's split the text into records based on %% lines
    
    # First, let's identify record boundaries
    # A record is a sequence of field lines separated by %% lines
    # %% line is exactly "%%" (no leading/trailing spaces based on description)
    
    records = []
    current_record = []
    
    for line in lines:
        if line == '%%':
            if current_record:
                records.append(current_record)
                current_record = []
            # If there are consecutive %% lines, they just separate empty records? 
            # Actually, let's think: if we have "a -> 1\n%%\n%%\nb -> 2", that's three records: {a:1}, {}, {b:2}
            # But wait, an empty record has no fields. Let's handle this properly.
        else:
            current_record.append(line)
    
    if current_record:
        records.append(current_record)
    
    # Now parse each record into a dict
    result = []
    for record_fields in records:
        d = {}
        for field_line in record_fields:
            if ' -> ' not in field_line:
                raise ValueError(f"Field line without ' -> ': {field_line}")
            key, encoded_value = field_line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            d[key] = value
        result.append(d)
    
    return result


def _decode_value(encoded: str):
    """Decode an encoded value string into a Python value."""
    if encoded.startswith('#'):
        # Integer: # optionally signed decimal integer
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
        # List: @ followed by items separated by ,
        rest = encoded[1:]
        if rest == '':
            return []
        items = _decode_list_items(rest)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _decode_list_items(rest: str) -> list[str]:
    """Decode list items from the part after @."""
    items = []
    current_item = []
    i = 0
    while i < len(rest):
        ch = rest[i]
        if ch == '\\' and i + 1 < len(rest):
            next_ch = rest[i + 1]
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
                # Unknown escape
                raise ValueError(f"Unknown escape in list item: \\{next_ch}")
        elif ch == ',':
            items.append(''.join(current_item))
            current_item = []
            i += 1
        else:
            current_item.append(ch)
            i += 1
    items.append(''.join(current_item))
    return items


def _decode_string(s: str) -> str:
    """Decode escape sequences in a string value."""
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
                # The extra \ before #, ?, @ is preserved as part of the string
                # Actually, in the canonical form, strings that start with #, ?, @ have an extra \
                # But when decoding, we just treat \# as literal \# in the string? 
                # Wait, let me re-read: "After escaping, a string value whose first character is #, ? or @ 
                # is written with one extra \ in front (the string #x is written \#x)"
                # So \# in the encoded form represents the character # in the string? Or does it represent \#?
                # "the string #x is written \#x" means the Python string "#x" is encoded as "\#x".
                # So when we decode \#, we get #.
                # Similarly, \\ becomes \, \n becomes newline.
                # And \# becomes #, \? becomes ?, \@ becomes @.
                result.append(next_ch)
                i += 2
            else:
                raise ValueError(f"Unknown escape in string: \\{next_ch}")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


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
        parts.append('\n'.join(field_lines))
    
    return '%%\n'.join(parts)


def _encode_value(value) -> str:
    """Encode a Python value into the canonical encoded string."""
    if isinstance(value, bool):
        # Must check bool before int since bool is subclass of int
        return '?on' if value else '?off'
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_list(items: list) -> str:
    """Encode a list of strings into the @... format."""
    if not items:
        return "@"
    encoded_items = [_encode_list_item(item) for item in items]
    return "@" + ",".join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes."""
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
    """Encode a string value, adding extra \ if it starts with #, ?, or @."""
    # First, encode the escapes
    encoded = []
    for ch in s:
        if ch == '\\':
            encoded.append('\\\\')
        elif ch == '\n':
            encoded.append('\\n')
        else:
            encoded.append(ch)
    result = ''.join(encoded)
    
    # Check if the original string starts with #, ?, or @
    if s and s[0] in ('#', '?', '@'):
        result = '\\' + result
    
    return result
```