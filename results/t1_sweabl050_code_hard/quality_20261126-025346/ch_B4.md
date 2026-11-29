```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split by lines
    lines = text.split('\n')
    
    # Split into records by '~~' lines
    records = []
    current_record = {}
    has_current = False
    
    for line in lines:
        if line == '~~':
            if has_current:
                records.append(current_record)
                current_record = {}
                has_current = False
        else:
            if line == '':
                # Empty line? The spec says each other line is one field.
                # But let's handle it: empty lines might be part of the format?
                # Actually, the spec says "Each other line is one field", so empty lines shouldn't appear
                # except possibly as part of the record structure. Let's skip empty lines or treat them as errors?
                # Looking at the spec: "An empty text means no records". 
                # Let's assume empty lines are not valid field lines and might be skipped or cause error.
                # But to be safe, let's skip empty lines.
                continue
            # Parse field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, value_str = line.split(' -> ', 1)
            value = decode_value(value_str)
            current_record[key] = value
            has_current = True
    
    # Don't forget the last record if it doesn't end with ~~
    if has_current:
        records.append(current_record)
    
    return records


def decode_value(value_str: str) -> object:
    """Decode an encoded value string into a Python object."""
    if value_str.startswith('#'):
        # Integer
        int_str = value_str[1:]
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: {value_str}")
    elif value_str.startswith('?'):
        # Boolean
        if value_str == '?true':
            return True
        elif value_str == '?false':
            return False
        else:
            raise ValueError(f"Unknown ? word: {value_str}")
    elif value_str.startswith('@'):
        # List
        rest = value_str[1:]
        if rest == '':
            return []
        items = decode_list_items(rest)
        return items
    else:
        # String
        return decode_string(value_str)


def decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
    result = []
    i = 0
    while i < len(s):
        if s[i] == '`':
            if i + 1 < len(s):
                next_char = s[i + 1]
                if next_char == '`':
                    result.append('`')
                    i += 2
                elif next_char == 'n':
                    result.append('\n')
                    i += 2
                elif next_char == '|':
                    result.append('|')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: `{next_char}")
            else:
                raise ValueError("Trailing backtick")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def decode_list_items(s: str) -> list:
    """Decode list items from the string after @."""
    items = []
    current = []
    i = 0
    while i < len(s):
        if s[i] == '`':
            if i + 1 < len(s):
                next_char = s[i + 1]
                if next_char == '`':
                    current.append('`')
                    i += 2
                elif next_char == 'n':
                    current.append('\n')
                    i += 2
                elif next_char == '|':
                    current.append('|')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: `{next_char}")
            else:
                raise ValueError("Trailing backtick")
        elif s[i] == '|':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(s[i])
            i += 1
    items.append(''.join(current))
    return items


def encode_value(value: object) -> str:
    """Encode a Python object into the encoded value string."""
    if isinstance(value, int):
        return f'#{value}'
    elif isinstance(value, bool):
        return '?true' if value else '?false'
    elif isinstance(value, list):
        return encode_list(value)
    elif isinstance(value, str):
        return encode_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def encode_string(s: str) -> str:
    """Encode a string value, handling escapes."""
    result = []
    for char in s:
        if char == '`':
            result.append('``')
        elif char == '\n':
            result.append('`n')
        elif char == '|':
            result.append('`|')
        else:
            result.append(char)
    return ''.join(result)


def encode_list(items: list) -> str:
    """Encode a list of strings."""
    if not items:
        return '@'
    encoded_items = [encode_string(item) for item in items]
    return '@' + '|'.join(encoded_items)


def dump(records: list[dict]) -> str:
    """Dump records into the record format text."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded = encode_value(value)
            field_lines.append(f'{key} -> {encoded}')
        parts.append('\n'.join(field_lines))
    
    return '~~\n'.join(parts)
```