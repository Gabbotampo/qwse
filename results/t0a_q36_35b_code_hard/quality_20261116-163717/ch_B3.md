```python
def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dicts."""
    if not text:
        return []
    
    # Split into lines, preserving empty lines if any (though spec says no blank lines)
    lines = text.split('\n')
    
    # Split records by lines that are exactly "~~"
    record_blocks = []
    current_block = []
    for line in lines:
        if line == '~~':
            record_blocks.append(current_block)
            current_block = []
        else:
            current_block.append(line)
    # Don't forget the last block if text doesn't end with ~~
    # Actually, looking at the spec: "Records are separated by a line consisting exactly of ~~"
    # If text ends with ~~ or not, we need to handle it.
    # Let's check: if the last line is ~~, current_block is empty and should be included? 
    # Actually, if we have "a -> 1\n~~\nb -> 2\n~~", we get two blocks.
    # If we have "a -> 1\n~~\nb -> 2", we get two blocks (second one has 'b -> 2').
    # If we have "a -> 1\n~~", we get one block with 'a -> 1' and one empty block? 
    # Let's think: "a -> 1\n~~" -> lines = ['a -> 1', '~~'] -> first iteration: current_block = ['a -> 1'], then ~~ -> record_blocks = [['a -> 1']], current_block = []. End: append [] -> [['a -> 1'], []]. That gives an empty record at the end.
    # But "a -> 1" alone (no ~~) -> lines = ['a -> 1'] -> current_block = ['a -> 1'], end: append -> [['a -> 1']]. One record.
    # "a -> 1\n~~\nb -> 2" -> lines = ['a -> 1', '~~', 'b -> 2'] -> first: cb=['a->1'], ~~ -> rb=[['a->1']], cb=[]; second: cb=['b->2']; end: rb=[['a->1'], ['b->2']]. Two records.
    # "a -> 1\n~~\nb -> 2\n~~" -> lines = ['a -> 1', '~~', 'b -> 2', '~~'] -> first: rb=[['a->1']], cb=[]; second: cb=['b->2']; third: ~~ -> rb=[['a->1'], ['b->2']], cb=[]; end: rb=[['a->1'], ['b->2'], []]. Three records? Hmm.
    # Actually, let's reconsider. The separator is a line of exactly ~~. Records are separated by it. So if we have two ~~, we have three records (including possibly empty ones at ends).
    # But the example shows two records with one ~~ between them.
    # Let's just collect all blocks and filter out empty ones? No, empty records are valid.
    # Actually, let's just process all blocks. An empty block means a record with no fields.
    
    records = []
    for block in record_blocks:
        record = {}
        for line in block:
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            record[key] = value
        records.append(record)
    
    return records


def _decode_value(encoded: str):
    """Decode an encoded value string to a Python value."""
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
        # List: @ item1;item2;... or @ alone for empty list
        if encoded == '@':
            return []
        items_str = encoded[1:]
        items = _decode_list_items(items_str)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _decode_string(s: str) -> str:
    """Decode escape sequences in a string value."""
    result = []
    i = 0
    while i < len(s):
        if s[i] == '^':
            if i + 1 >= len(s):
                raise ValueError(f"Trailing ^ in string: {s}")
            next_char = s[i + 1]
            if next_char == '^':
                result.append('^')
                i += 2
            elif next_char == 'n':
                result.append('\n')
                i += 2
            elif next_char == ';':
                result.append(';')
                i += 2
            else:
                raise ValueError(f"Unknown escape in string: ^{next_char}")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _decode_list_items(items_str: str) -> list[str]:
    """Decode the items inside a list (after the @)."""
    # Split by ; but respect escapes
    items = []
    current = []
    i = 0
    while i < len(items_str):
        if items_str[i] == '^':
            if i + 1 >= len(items_str):
                raise ValueError(f"Trailing ^ in list items: {items_str}")
            next_char = items_str[i + 1]
            if next_char == '^':
                current.append('^')
                i += 2
            elif next_char == 'n':
                current.append('\n')
                i += 2
            elif next_char == ';':
                current.append(';')
                i += 2
            else:
                raise ValueError(f"Unknown escape in list items: ^{next_char}")
        elif items_str[i] == ';':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(items_str[i])
            i += 1
    items.append(''.join(current))
    
    # Check for empty strings in list items
    for item in items:
        if item == '':
            raise ValueError(f"Empty string in list: {items_str}")
    
    return items


def dump(records: list[dict]) -> str:
    """Dump a list of records to the record format string."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(f"{key} -> {encoded}")
        parts.append('\n'.join(field_lines))
    
    return '~~\n'.join(parts)


def _encode_value(value) -> str:
    """Encode a Python value to its string representation."""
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


def _encode_string(s: str) -> str:
    """Encode a string value, adding extra ^ if needed."""
    # First, escape ^, n, ; in the string
    escaped = []
    for ch in s:
        if ch == '^':
            escaped.append('^^')
        elif ch == '\n':
            escaped.append('^n')
        elif ch == ';':
            escaped.append('^;')
        else:
            escaped.append(ch)
    escaped_str = ''.join(escaped)
    
    # Check if the first character of the original string is #, ?, or @
    # If so, we need to add an extra ^ in front
    if s and s[0] in ('#', '?', '@'):
        return f"^{escaped_str}"
    return escaped_str


def _encode_list(lst: list) -> str:
    """Encode a list value."""
    if not lst:
        return "@"
    
    items = []
    for item in lst:
        if not isinstance(item, str):
            raise ValueError(f"List item is not a string: {item}")
        if item == '':
            raise ValueError(f"Empty string in list")
        # Encode each item: escape ^, n, ; but no extra ^ for first char
        escaped = []
        for ch in item:
            if ch == '^':
                escaped.append('^^')
            elif ch == '\n':
                escaped.append('^n')
            elif ch == ';':
                escaped.append('^;')
            else:
                escaped.append(ch)
        items.append(''.join(escaped))
    
    return "@" + ";".join(items)
```