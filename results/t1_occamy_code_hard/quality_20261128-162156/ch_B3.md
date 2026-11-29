```python
def parse(text: str) -> list[dict]:
    if text == "":
        return []
    records = []
    current = {}
    # Split into lines but we need to handle the ~~ separator and field lines.
    # The text may have trailing newline? The format says records separated by ~~.
    # Let's split by lines.
    lines = text.split("\n")
    # We need to be careful: the input might end with \n or not.
    # Let's process line by line.
    for line in lines:
        if line == "~~":
            if current:
                records.append(current)
                current = {}
            # If there's an empty current (e.g. consecutive ~~), that's a bit ambiguous.
            # Actually, let's think. The format: records separated by ~~. Each other line is a field.
            # An empty text means no records.
            # What about ~~ at the start? That would be a separator with no preceding record.
            # Let's handle: we accumulate fields into current. When we hit ~~ we finalize.
        elif line == "":
            # Empty line in the middle? The spec says no blank lines anywhere in dump.
            # But parse should raise ValueError for malformed? An empty line is not a field line.
            # Let's treat empty line as error.
            raise ValueError("empty line")
        else:
            # It's a field line: key -> value
            if " -> " not in line:
                raise ValueError(f"bad field line: {line!r}")
            key, _, val = line.partition(" -> ")
            # key made of letters and _
            if not key or not all(c.isalpha() or c == "_" for c in key):
                raise ValueError(f"bad key: {key!r}")
            current[key] = _parse_value(val)
    if current:
        records.append(current)
    return records


def _parse_value(s: str):
    if s.startswith("#"):
        num_part = s[1:]
        if num_part == "":
            raise ValueError("bad integer")
        try:
            return int(num_part, 10)
        except ValueError:
            raise ValueError(f"bad integer: {s!r}")
    elif s.startswith("?"):
        word = s[2:]
        if word == "on":
            return True
        elif word == "off":
            return False
        else:
            raise ValueError(f"unknown ? word: {s!r}")
    elif s.startswith("@"):
        rest = s[1:]
        if rest == "":
            return []
        items = _split_list_items(rest)
        return items
    else:
        return _parse_string(s, is_list_item=False)


def _split_list_items(s: str) -> list:
    # split by ; but respecting escapes
    items = []
    current = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "^":
            if i + 1 >= len(s):
                raise ValueError("trailing escape")
            nxt = s[i + 1]
            if nxt == "^":
                current.append("^")
                i += 2
            elif nxt == "n":
                current.append("\n")
                i += 2
            elif nxt == ";":
                current.append(";")
                i += 2
            else:
                raise ValueError(f"unknown escape: ^{nxt}")
        elif c == ";":
            item = "".join(current)
            if item == "":
                raise ValueError("empty list item")
            items.append(item)
            current = []
            i += 1
        else:
            current.append(c)
            i += 1
    item = "".join(current)
    if item == "":
        raise ValueError("empty list item")
    items.append(item)
    return items


def _parse_string(s: str, is_list_item: bool) -> str:
    # Parse an escaped string. 
    chars = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "^":
            if i + 1 >= len(s):
                raise ValueError("trailing escape")
            nxt = s[i + 1]
            if nxt == "^":
                chars.append("^")
                i += 2
            elif nxt == "n":
                chars.append("\n")
                i += 2
            elif nxt == ";":
                if is_list_item:
                    chars.append(";")
                    i += 2
                else:
                    raise ValueError("invalid escape ^; in string")
            else:
                raise ValueError(f"unknown escape: ^{nxt}")
        else:
            chars.append(c)
            i += 1
    return "".join(chars)


def dump(records: list[dict]) -> str:
    parts = []
    for rec in records:
        field_lines = []
        for key, val in rec.items():
            encoded = _encode_value(val)
            field_lines.append(f"{key} -> {encoded}")
        parts.append("\n".join(field_lines))
    return "\n~~\n".join(parts)


def _encode_value(val):
    if isinstance(val, int):
        return f"#{val}"
    elif val is True:
        return "?on"
    elif val is False:
        return "?off"
    elif isinstance(val, list):
        if len(val) == 0:
            return "@"
        items = []
        for item in val:
            if not isinstance(item, str):
                raise ValueError("list items must be strings")
            items.append(_encode_list_item(item))
        return "@" + ";".join(items)
    elif isinstance(val, str):
        return _encode_string(val)
    else:
        raise ValueError(f"unknown type: {type(val)}")


def _encode_list_item(item: str) -> str:
    # Encode a list item with escapes. No extra ^ for # ? @.
    return _encode_string_inner(item, add_prefix=False)


def _encode_string(s: str) -> str:
    # Encode a string value. If after escaping the first char is # ? @, add extra ^.
    encoded = _encode_string_inner(s, add_prefix=True)
    if encoded and encoded[0] in "#@?":
        return "^" + encoded
    return encoded


def _encode_string_inner(s: str, add_prefix: bool) -> str:
    chars = []
    for c in s:
        if c == "^":
            chars.append("^^")
        elif c == "\n":
            chars.append("^n")
        elif c == ";":
            # In string values (not list items), ; is written literally? 
            # The escape ^; is only for list items. In strings, ; is just ;.
            chars.append(";")
        else:
            chars.append(c)
    result = "".join(chars)
    return result
```