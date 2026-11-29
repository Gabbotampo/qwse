```python
import re


def _encode_value(value, is_list_item=False):
    """Encode a Python value to its canonical escaped string representation."""
    if isinstance(value, int):
        return "#" + str(value)
    if isinstance(value, bool):
        return "?on" if value else "?off"
    if isinstance(value, list):
        if not value:
            return "@"
        items = [_encode_value(item, is_list_item=True) for item in value]
        return "@" + ",".join(items)
    # It's a str
    s = value
    # First, handle escaping within the string
    # We need to escape backslashes and newlines, and for list items also commas
    # But the "extra backslash" for leading # ? @ is done after escaping
    # Let's build the escaped content
    result = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "\\":
            result.append("\\\\")
            i += 1
        elif ch == "\n":
            result.append("\\n")
            i += 1
        elif ch == "," and is_list_item:
            result.append("\\,")
            i += 1
        else:
            result.append(ch)
            i += 1
    escaped = "".join(result)
    # If this is a string value (not a list item) and the first char is # ? @,
    # prepend a backslash
    if not is_list_item and escaped and escaped[0] in "#?@":
        escaped = "\\" + escaped
    return escaped


def _decode_value(raw):
    """Decode an encoded value string to a Python value."""
    if not raw:
        # Hmm, empty string? The format says anything else -> str.
        # But could an empty string be produced? Let's handle it.
        return ""
    first = raw[0]
    if first == "#":
        rest = raw[1:]
        # Parse optionally signed decimal integer
        if rest == "":
            raise ValueError("bad integer")
        try:
            return int(rest)
        except ValueError:
            raise ValueError("bad integer")
    if first == "?":
        if raw == "?on":
            return True
        if raw == "?off":
            return False
        raise ValueError("unknown ? word")
    if first == "@":
        rest = raw[1:]
        if rest == "":
            return []
        # Split by unescaped commas
        items = _split_list_items(rest)
        return [_decode_value(item) for item in items]
    # Anything else -> str, but we need to unescape
    return _unescape_string(raw, is_list_item=False)


def _split_list_items(s):
    """Split a list content string by unescaped commas."""
    items = []
    current = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "\\":
            if i + 1 < n:
                current.append(s[i + 1])
                i += 2
            else:
                # trailing backslash - treat as literal? 
                # Actually a trailing backslash at end is ambiguous. Let's keep it as literal backslash
                current.append("\\")
                i += 1
        elif ch == ",":
            items.append("".join(current))
            current = []
            i += 1
        else:
            current.append(ch)
            i += 1
    items.append("".join(current))
    return items


def _unescape_string(raw, is_list_item=False):
    """Unescape an encoded string value."""
    result = []
    i = 0
    n = len(raw)
    while i < n:
        ch = raw[i]
        if ch == "\\":
            if i + 1 < n:
                next_ch = raw[i + 1]
                if next_ch == "\\":
                    result.append("\\")
                    i += 2
                elif next_ch == "n":
                    result.append("\n")
                    i += 2
                elif next_ch == "," and is_list_item:
                    result.append(",")
                    i += 2
                else:
                    raise ValueError("unknown escape")
            else:
                # trailing backslash
                result.append("\\")
                i += 1
        else:
            result.append(ch)
            i += 1
    return "".join(result)


def parse(text: str) -> list[dict]:
    """Parse text into a list of record dicts."""
    if text == "":
        return []
    records = []
    # Split by %% lines
    # Records are separated by a line consisting exactly of %%
    lines = text.split("\n")
    current_fields = []
    for line in lines:
        if line == "%%":
            if current_fields:
                record = {}
                for field in current_fields:
                    key, value = _parse_field(field)
                    record[key] = value
                records.append(record)
                current_fields = []
            # If there are consecutive %% lines, that would create empty current_fields, which we skip
        else:
            current_fields.append(line)
    # After the last line, if there are pending fields, that's a record without trailing %%
    if current_fields:
        record = {}
        for field in current_fields:
            key, value = _parse_field(field)
            record[key] = value
        records.append(record)
    return records


def _parse_field(field):
    """Parse a single field line 'key -> value'."""
    # Find the first ' -> '
    idx = field.find(" -> ")
    if idx == -1:
        raise ValueError("field line without ' -> ': " + repr(field))
    key = field[:idx]
    raw_value = field[idx + 4:]
    # Validate key: letters and _
    if not key or not re.match(r'^[A-Za-z_]+$', key):
        raise ValueError("invalid key: " + repr(key))
    value = _decode_value(raw_value)
    return key, value


def dump(records: list[dict]) -> str:
    """Dump records into canonical text."""
    if not records:
        return ""
    parts = []
    for record in records:
        field_lines = []
        for key, value in record.items():
            encoded = _encode_value(value)
            field_lines.append(key + " -> " + encoded)
        parts.append("\n".join(field_lines))
    return "%%\n".join(parts)
```