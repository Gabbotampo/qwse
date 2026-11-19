```python
import re
from typing import Any


def parse(text: str) -> list[dict]:
    """Parse the record format text into a list of dictionaries."""
    if not text:
        return []

    # Split into lines, preserving empty lines if any (though spec says no blank lines)
    lines = text.split('\n')

    # Split records by lines that are exactly "%%"
    record_blocks = []
    current_block = []
    for line in lines:
        if line == '%%':
            record_blocks.append(current_block)
            current_block = []
        else:
            current_block.append(line)
    record_blocks.append(current_block)

    # Filter out empty blocks that result from trailing %% or empty text
    # But we need to be careful: an empty block means no fields for that record
    records = []
    for block in record_blocks:
        record = {}
        for line in block:
            if '=' not in line:
                raise ValueError(f"Field line without '=': {line}")
            key, encoded_value = line.split('=', 1)
            # Validate key: letters and _
            if not re.match(r'^[A-Za-z_]+$', key):
                raise ValueError(f"Invalid key: {key}")
            value = _decode_value(encoded_value)
            record[key] = value
        records.append(record)

    return records


def _decode_value(encoded: str) -> Any:
    """Decode an encoded value string into a Python value."""
    if encoded.startswith('#'):
        # Integer: # optionally signed decimal integer
        int_str = encoded[1:]
        if int_str == '':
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
        # List: @ item1;item2;... or @ for empty list
        list_str = encoded[1:]
        if list_str == '':
            return []
        items = _decode_list_items(list_str)
        return items
    else:
        # String: decode escapes
        return _decode_string(encoded)


def _decode_list_items(list_str: str) -> list[str]:
    """Decode list items from the string after @, handling escapes."""
    items = []
    current_item = []
    i = 0
    while i < len(list_str):
        ch = list_str[i]
        if ch == '\\' and i + 1 < len(list_str):
            next_ch = list_str[i + 1]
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
            if item_str == '':
                raise ValueError("Empty string in list")
            items.append(item_str)
            current_item = []
            i += 1
        else:
            current_item.append(ch)
            i += 1
    # Last item
    if current_item:
        item_str = ''.join(current_item)
        if item_str == '':
            raise ValueError("Empty string in list")
        items.append(item_str)
    return items


def _decode_string(s: str) -> str:
    """Decode a string value, handling escapes."""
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
                # The extra \ before #, ?, @ is part of the encoding for strings
                # that start with these characters. We keep them as literal characters.
                result.append(next_ch)
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{next_ch}")
        else:
            result.append(ch)
            i += 1
    return ''.join(result)


def _encode_value(value: Any) -> str:
    """Encode a Python value into the encoded format."""
    if isinstance(value, bool):
        return '?true' if value else '?false'
    elif isinstance(value, int):
        return f'#{value}'
    elif isinstance(value, list):
        return _encode_list(value)
    elif isinstance(value, str):
        return _encode_string(value)
    else:
        raise ValueError(f"Unknown value type: {type(value)}")


def _encode_string(s: str) -> str:
    """Encode a string value, handling escapes and the extra \ for #, ?, @."""
    # First, check if the string starts with #, ?, or @
    # If so, we need to add an extra \ in front
    needs_extra_backslash = len(s) > 0 and s[0] in ('#', '?', '@')

    # Encode the string content
    encoded_content = _encode_string_content(s)

    if needs_extra_backslash:
        return '\\' + encoded_content
    return encoded_content


def _encode_string_content(s: str) -> str:
    """Encode the content of a string, handling \\ and \n."""
    result = []
    for ch in s:
        if ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)


def _encode_list(lst: list) -> str:
    """Encode a list of strings."""
    if not lst:
        return '@'
    items = []
    for item in lst:
        if not isinstance(item, str):
            raise ValueError(f"List item is not a string: {item}")
        if item == '':
            raise ValueError("Empty string in list")
        items.append(_encode_list_item(item))
    return '@' + ';'.join(items)


def _encode_list_item(item: str) -> str:
    """Encode a single list item, handling ; and \\ and \n."""
    result = []
    for ch in item:
        if ch == ';':
            result.append('\\;')
        elif ch == '\\':
            result.append('\\\\')
        elif ch == '\n':
            result.append('\\n')
        else:
            result.append(ch)
    return ''.join(result)


def dump(records: list[dict]) -> str:
    """Dump records into the record format text."""
    if not records:
        return ""

    parts = []
    for record in records:
        fields = []
        for key, value in record.items():
            encoded_value = _encode_value(value)
            fields.append(f'{key}={encoded_value}')
        parts.append('\n'.join(fields))

    return '%%\n'.join(parts)
```