```python
import re


def _decode_value(raw: str):
    """Decode an encoded value string into a Python object."""
    if raw.startswith("#"):
        rest = raw[1:]
        if rest == "":
            raise ValueError("bad integer")
        try:
            return int(rest, 10)
        except ValueError:
            raise ValueError("bad integer")
    if raw == "?true":
        return True
    if raw == "?false":
        return False
    if raw.startswith("?"):
        raise ValueError("unknown ? word")
    if raw.startswith("@"):
        inner = raw[1:]
        if inner == "":
            return []
        items = _split_list_items(inner)
        result = []
        for item in items:
            if item == "":
                raise ValueError("list item must be non-empty")
            result.append(item)
        return result
    # Anything else -> str, but must be a valid escaped string
    return _decode_string(raw)


def _split_list_items(inner: str) -> list:
    """Split the inner part of a @ list by unescaped semicolons."""
    items = []
    current = []
    i = 0
    while i < len(inner):
        ch = inner[i]
        if ch == "\\":
            if i + 1 >= len(inner):
                raise ValueError("unknown escape")
            next_ch = inner[i + 1]
            if next_ch == ";":
                current.append(";")
                i += 2
            elif next_ch == "\\":
                current.append("\\")
                i += 2
            elif next_ch == "n":
                current.append("\n")
                i += 2
            else:
                raise ValueError("unknown escape")
        elif ch == ";":
            items.append("".join(current))
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    items.append("".join(current))
    return items


def _decode_string(raw: str) -> str:
    """Decode an escaped string value."""
    result = []
    i = 0
    while i < len(raw):
        ch = raw[i]
        if ch == "\\":
            if i + 1 >= len(raw):
                raise ValueError("unknown escape")
            next_ch = raw[i + 1]
            if next_ch == "\\":
                result.append("\\")
                i += 2
            elif next_ch == "n":
                result.append("\n")
                i += 2
            elif next_ch in "#@?":
                # This shouldn't appear in a plain string value because
                # dump adds an extra backslash. But if it does, treat as
                # literal? The spec says the extra backslash is the only
                # place where \ may precede #, ?, or @. So encountering
                # \# in a plain string value is an unknown escape.
                raise ValueError("unknown escape")
            else:
                raise ValueError("unknown escape")
        else:
            result.append(ch)
            i += 1
    return "".join(result)


def _encode_value(value) -> str:
    """Encode a Python value into its canonical encoded form."""
    if isinstance(value, int):
        # Note: bool is a subclass of int, so check bool first
        return "#" + str(value)
    if isinstance(value, bool):
        return "?true" if value else "?false"
    if isinstance(value, list):
        items = [_encode_list_item(item) for item in value]
        return "@" + ";".join(items)
    if isinstance(value, str):
        return _encode_string(value)
    raise ValueError("unknown value type")


def _encode_list_item(item: str) -> str:
    """Encode a list item (always a non-empty string)."""
    # List items never get the extra backslash before #, ?, @
    return _encode_escapes(item)


def _encode_string(value: str) -> str:
    """Encode a string value, adding extra backslash if it starts with #, ?, @."""
    escaped = _encode_escapes(value)
    if escaped and escaped[0] in "#@?":
        return "\\" + escaped
    return escaped


def _encode_escapes(value: str) -> str:
    """Encode backslashes and newlines in a string."""
    result = []
    for ch in value:
        if ch == "\\":
            result.append("\\\\")
        elif ch == "\n":
            result.append("\\n")
        else:
            result.append(ch)
    return "".join(result)


def parse(text: str) -> list[dict]:
    """Parse a text in the record format into a list of dicts."""
    if text == "":
        return []
    
    # Split into lines
    lines = text.split("\n")
    
    records = []
    current_record = None
    
    for line in lines:
        if line == "%%":
            if current_record is not None:
                records.append(current_record)
                current_record = None
            # If there's a %% with no preceding record, it's just a separator
            continue
        
        # This line is a field
        if "=" not in line:
            raise ValueError("field line without =")
        
        key, _, raw_value = line.partition("=")
        
        # Validate key
        if not key or not re.fullmatch(r'[A-Za-z_]+', key):
            raise ValueError("invalid key")
        
        value = _decode_value(raw_value)
        
        if current_record is None:
            current_record = {}
        current_record[key] = value
    
    # Don't forget the last record if the text doesn't end with %%
    if current_record is not None:
        records.append(current_record)
    
    return records


def dump(records: list[dict]) -> str:
    """Dump a list of records into the canonical text format."""
    if not records:
        return ""
    
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(key + "=" + encoded)
        parts.append("\n".join(field_lines))
    
    return "%%\n".join(parts)
```