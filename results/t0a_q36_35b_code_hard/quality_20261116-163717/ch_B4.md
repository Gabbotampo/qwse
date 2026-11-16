```python
import re
from typing import Any


def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []

    # Split into lines, preserving empty lines if any (though spec says no blank lines in dump)
    # We need to handle the separator line which is exactly "~~"
    lines = text.split('\n')

    # Remove trailing empty string if text ends with newline? 
    # The spec says dump writes no trailing newline, so text from dump won't have trailing \n.
    # But parse should handle it robustly. Let's strip trailing newline if present for splitting.
    if text.endswith('\n'):
        lines = lines[:-1]

    records = []
    current_record = {}
    record_keys_order = []

    for line in lines:
        if line == '~~':
            if current_record is not None:
                records.append(current_record)
            current_record = {}
            record_keys_order = []
        else:
            # Parse field line: key -> value
            if ' -> ' not in line:
                raise ValueError(f"Field line without ' -> ': {line}")
            key, encoded_value = line.split(' -> ', 1)
            value = _decode_value(encoded_value)
            current_record[key] = value
            record_keys_order.append(key)

    # If there's a record after the last ~~ or if there were no lines but text wasn't empty?
    # Actually, if text is just "~~", we get one empty record? Let's check.
    # "Records are separated by a line consisting exactly of ~~"
    # If text is "a -> 1~~b -> 2", that's two records.
    # If text is "a -> 1", that's one record.
    # If text is "~~", that's one empty record? Or no records?
    # Let's think: "a -> 1~~b -> 2" -> split by ~~ -> ["a -> 1", "b -> 2"] -> two records.
    # "a -> 1" -> one record.
    # "~~" -> one empty record? Or zero?
    # The spec says "An empty text means no records". "~~" is not empty text.
    # Let's assume "~~" produces one empty record.
    if current_record is not None:
        records.append(current_record)

    return records


def _decode_value(encoded: str) -> Any:
    """Decode an encoded value string into a Python value."""
    if encoded.startswith('#'):
        # Integer: # optionally signed decimal integer
        int_str = encoded[1:]
        if not int_str:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
        try:
            return int(int_str, 10)
        except ValueError:
            raise ValueError(f"Bad integer: #{encoded[1:]}")
    elif encoded.startswith('?'):
        # Boolean: ?true or ?false
        bool_str = encoded[1:]
        if bool_str == 'true':
            return True
        elif bool_str == 'false':
            return False
        else:
            raise ValueError(f"Unknown ? word: ?{bool_str}")
    elif encoded.startswith('@'):
        # List: @ items separated by |
        items_str = encoded[1:]
        if items_str == '':
            return []
        # Split by |, but need to handle escaped |
        items = _split_list_items(items_str)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _split_list_items(items_str: str) -> list[str]:
    """Split list items by |, respecting escapes."""
    items = []
    current = []
    i = 0
    while i < len(items_str):
        ch = items_str[i]
        if ch == '`':
            if i + 1 < len(items_str):
                next_ch = items_str[i + 1]
                if next_ch == '`':
                    current.append('`')
                    i += 2
                elif next_ch == 'n':
                    current.append('\n')
                    i += 2
                elif next_ch == '|':
                    current.append('|')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: `{next_ch}")
            else:
                raise ValueError("Trailing backtick")
        elif ch == '|':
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
        if ch == '`':
            if i + 1 < len(s):
                next_ch = s[i + 1]
                if next_ch == '`':
                    result.append('`')
                    i += 2
                elif next_ch == 'n':
                    result.append('\n')
                    i += 2
                elif next_ch == '|':
                    # In strings, | is just a regular char, but in list items it's a separator.
                    # Wait, the spec says: "In strings and list items, `` is a literal ` and `n is a newline. In list items `| is a literal |."
                    # So in strings, | is just |. In list items, | is a separator unless escaped.
                    # But here we are decoding a string value, not a list item.
                    # So | in a string is just |.
                    result.append('|')
                    i += 2
                else:
                    raise ValueError(f"Unknown escape: `{next_ch}")
            else:
                raise ValueError("Trailing backtick")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump records into the canonical text format."""
    if not records:
        return ""

    parts = []
    for record in records:
        field_lines = []
        for key in record:
            value = record[key]
            encoded = _encode_value(value)
            field_lines.append(f"{key} -> {encoded}")
        parts.append('\n'.join(field_lines))

    return '~~\n'.join(parts)


def _encode_value(value: Any) -> str:
    """Encode a Python value into the canonical string format."""
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return f"?{'true' if value else 'false'}"
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown type: {type(value)}")


def _encode_list(items: list[str]) -> str:
    """Encode a list of strings."""
    if not items:
        return "@"
    encoded_items = [_encode_list_item(item) for item in items]
    return "@" + "|".join(encoded_items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling escapes and literal |."""
    # In list items, | is a separator, so we need to escape it if it's part of the item.
    # Also, ` is an escape character.
    result = []
    for ch in item:
        if ch == '`':
            result.append('``')
        elif ch == '|':
            result.append('`|')
        elif ch == '\n':
            result.append('`n')
        else:
            result.append(ch)
    return ''.join(result)


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and the extra backtick for #, ?, @."""
    # First, check if the string starts with #, ?, or @
    # If so, we need to add an extra backtick in front.
    # But wait, the spec says: "After escaping, a string value whose first character is #, ? or @ is written with one extra ` in front"
    # So we first escape the string, then check the first character of the escaped string.
    
    # Let's escape the string first.
    escaped = []
    for ch in s:
        if ch == '`':
            escaped.append('``')
        elif ch == '\n':
            escaped.append('`n')
        elif ch == '|':
            # In strings, | is just |, no escape needed.
            escaped.append('|')
        else:
            escaped.append(ch)
    escaped_str = ''.join(escaped)
    
    # Check if the first character of the escaped string is #, ?, or @
    if escaped_str and escaped_str[0] in ('#', '?', '@'):
        return f"`{escaped_str}"
    else:
        return escaped_str
```