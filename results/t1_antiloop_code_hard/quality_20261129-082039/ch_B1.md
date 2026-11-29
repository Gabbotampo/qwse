```python
def parse(text: str) -> list[dict]:
    """Parse the custom record format text into a list of dictionaries."""
    if not text:
        return []
    
    # Split by the record separator
    record_blocks = text.split('%%')
    
    records = []
    for block in record_blocks:
        if not block.strip():
            # Empty block between separators or at ends - skip
            continue
        
        # Split block into lines
        lines = block.split('\n')
        record = {}
        for line in lines:
            if not line:
                continue
            if '=' not in line:
                raise ValueError(f"Field line without '=': {line}")
            
            key, value_str = line.split('=', 1)
            # Validate key: letters and _
            if not key or not all(c.isalpha() or c == '_' for c in key):
                raise ValueError(f"Invalid key: {key}")
            
            value = _decode_value(value_str)
            record[key] = value
        
        if record:
            records.append(record)
    
    return records


def _decode_value(value_str: str):
    """Decode an encoded value string into a Python object."""
    if not value_str:
        return ''
    
    first_char = value_str[0]
    
    if first_char == '#':
        # Integer: # followed by optionally signed decimal integer
        int_str = value_str[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{value_str}")
        try:
            return int(int_str)
        except ValueError:
            raise ValueError(f"Bad integer: #{value_str}")
    
    elif first_char == '?':
        # Boolean: ?true or ?false
        if value_str == '?true':
            return True
        elif value_str == '?false':
            return False
        else:
            raise ValueError(f"Unknown ? word: {value_str}")
    
    elif first_char == '@':
        # List: @ followed by items separated by ;
        rest = value_str[1:]
        if rest == '':
            return []
        
        items = _decode_list_items(rest)
        return items
    
    else:
        # Plain string
        return _decode_string(value_str)


def _decode_list_items(rest: str) -> list[str]:
    """Decode the items in a list (after the @)."""
    items = []
    current_item = []
    i = 0
    while i < len(rest):
        ch = rest[i]
        if ch == '\\':
            if i + 1 >= len(rest):
                raise ValueError("Trailing backslash in list item")
            next_ch = rest[i + 1]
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
    item_str = ''.join(current_item)
    if not item_str:
        raise ValueError("Empty list item")
    items.append(item_str)
    
    return items


def _decode_string(value_str: str) -> str:
    """Decode a plain string value, handling escapes."""
    result = []
    i = 0
    while i < len(value_str):
        ch = value_str[i]
        if ch == '\\':
            if i + 1 >= len(value_str):
                raise ValueError("Trailing backslash in string")
            next_ch = value_str[i + 1]
            if next_ch == '\\':
                result.append('\\')
                i += 2
            elif next_ch == 'n':
                result.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape in string: \\{next_ch}")
        else:
            result.append(ch)
            i += 1
    
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump a list of records into the custom record format text."""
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
    """Encode a Python value into the custom format string."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return '?true' if value else '?false'
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unsupported type: {type(value)}")


def _encode_list(items: list[str]) -> str:
    """Encode a list of strings into the @... format."""
    encoded_items = [_encode_list_item(item) for item in items]
    return '@' + ';'.join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes."""
    result = []
    for ch in item:
        if ch == '\\':
            result.append('\\\\')
        elif ch == ';':
            result.append('\\;')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)


def _encode_string(value: str) -> str:
    """Encode a plain string value, handling escapes and special prefixes."""
    # First, escape the string content
    escaped = _escape_string_content(value)
    
    # Check if the first character of the original string is #, ?, or @
    # If so, we need to add a backslash before it
    if value and value[0] in ('#', '?', '@'):
        # We need to escape the first character
        # The escaped string starts with the escaped version of value[0]
        # We need to prepend a backslash before that
        # But we need to be careful: the first character of the escaped string
        # is the escaped version of value[0]
        
        # Let's re-encode: escape the whole string, then if the original first char
        # was special, we need to ensure the escaped version has a backslash before it
        
        # Actually, let's think about this differently.
        # The rule says: "After escaping, a string value whose first character is #, ? or @ 
        # is written with one extra \ in front (the string #x is written \#x)"
        
        # So we escape the content first, then check if the ORIGINAL first char was special.
        # If so, we prepend a backslash to the escaped result.
        
        # But wait - the escaped result might start with a backslash already (if the first char
        # was a backslash or newline). We need to prepend another backslash.
        
        # Let me re-read: "this is the only place where \ may precede #, ? or @"
        # So the backslash we add is specifically to escape the #, ?, or @ character.
        
        # So the algorithm is:
        # 1. Escape the string content normally
        # 2. If the original string's first character is #, ?, or @, prepend a backslash
        
        # Let's verify with the example: value = "#x"
        # Step 1: escape "#x" -> "#x" (no special chars to escape)
        # Step 2: first char is '#', so prepend '\' -> "\#x"
        # That matches the example!
        
        # Another example: value = "\\x" (backslash followed by x)
        # Step 1: escape "\\x" -> "\\\\x" (backslash becomes double backslash)
        # Step 2: first char of original is '\\', not #/?/@, so no prepend
        # Result: "\\\\x"
        
        # Another example: value = "#\\x" (hash, backslash, x)
        # Step 1: escape "#\\x" -> "#\\\\x" (backslash becomes double backslash)
        # Step 2: first char of original is '#', so prepend '\' -> "\\#\\\\x"
        # Hmm, that seems right. The first character of the original is '#', so we prepend a backslash.
        # The escaped content is "#\\\\x", so prepending gives "\\#\\\\x".
        
        # Let me verify: if we parse "\\#\\\\x", what do we get?
        # First char is '\\', next is '#', so we have a literal backslash followed by '#'.
        # Wait, no. Let me re-check the parsing.
        
        # Actually, I think I'm overcomplicating this. Let me just implement it as described.
        pass
    
    # Re-encode properly
    escaped = _escape_string_content(value)
    
    if value and value[0] in ('#', '?', '@'):
        escaped = '\\' + escaped
    
    return escaped


def _escape_string_content(value: str) -> str:
    """Escape the content of a string for encoding."""
    result = []
    for ch in value:
        if ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)
```