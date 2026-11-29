```python
import re


def parse(text: str) -> list[dict]:
    if text == "":
        return []
    records = []
    current = {}
    for line in text.split("\n"):
        if line == "%%":
            if current:
                records.append(current)
                current = {}
            continue
        if line == "":
            # blank line: treat as a field with empty key? The spec says each other line is one field.
            # A blank line has no '=', so it should raise ValueError.
            raise ValueError("blank line is not a valid field")
        m = line.split("=", 1)
        if len(m) != 2:
            raise ValueError(f"field line without '=': {line!r}")
        key, value = m
        if not re.fullmatch(r"[A-Za-z_]+", key):
            raise ValueError(f"invalid key: {key!r}")
        current[key] = _parse_value(value)
    if current:
        records.append(current)
    return records


def _parse_value(value: str):
    if value == "":
        return ""
    if value.startswith("#"):
        rest = value[1:]
        if rest == "":
            return 0
        try:
            return int(rest, 0)
        except ValueError:
            raise ValueError(f"bad integer: {value!r}")
    if value.startswith("?"):
        word = value[1:]
        if word == "true":
            return True
        if word == "false":
            return False
        raise ValueError(f"unknown ? word: {value!r}")
    if value.startswith("@"):
        rest = value[1:]
        if rest == "":
            return []
        items = _parse_list_items(rest)
        return items
    return _parse_string(value)


def _parse_list_items(rest: str):
    items = []
    i = 0
    n = len(rest)
    current = []
    while i < n:
        c = rest[i]
        if c == "\\":
            if i + 1 >= n:
                raise ValueError("trailing backslash in list")
            nxt = rest[i + 1]
            if nxt == ";":
                current.append("\\;")
                i += 2
                continue
            if nxt == "\\":
                current.append("\\\\")
                i += 2
                continue
            if nxt == "n":
                current.append("\n")
                i += 2
                continue
            raise ValueError(f"unknown escape in list: \\{nxt}")
        if c == ";":
            items.append("".join(current))
            current = []
            i += 1
            continue
        current.append(c)
        i += 1
    items.append("".join(current))
    return items


def _parse_string(value: str):
    # A string value: decode escapes. But note that the first char might be #, ?, @
    # which are special only if not escaped. Since we already handled those prefixes above,
    # here value does NOT start with #, ?, @ (unless escaped, e.g. \#x -> starts with \).
    # Actually, if value starts with \# then it's a string value starting with #.
    # We need to decode escapes.
    result = []
    i = 0
    n = len(value)
    while i < n:
        c = value[i]
        if c == "\\":
            if i + 1 >= n:
                raise ValueError("trailing backslash in string")
            nxt = value[i + 1]
            if nxt == "\\":
                result.append("\\")
                i += 2
                continue
            if nxt == "n":
                result.append("\n")
                i += 2
                continue
            if nxt == "#":
                result.append("#")
                i += 2
                continue
            if nxt == "?":
                result.append("?")
                i += 2
                continue
            if nxt == "@":
                result.append("@")
                i += 2
                continue
            raise ValueError(f"unknown escape in string: \\{nxt}")
        result.append(c)
        i += 1
    return "".join(result)


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    parts = []
    for rec in records:
        fields = []
        for key, value in rec.items():
            fields.append(f"{key}={_dump_value(value)}")
        parts.append("\n".join(fields))
    return "%%\n".join(parts)


def _dump_value(value):
    if isinstance(value, bool):
        return "?true" if value else "?false"
    if isinstance(value, int):
        return f"#{value}"
    if isinstance(value, list):
        return "@" + ";".join(_dump_list_item(item) for item in value)
    return _dump_string(value)


def _dump_list_item(item: str):
    # List items never get the extra \ before #, ?, @
    s = _dump_string(item)
    return s


def _dump_string(value: str):
    # Check if first char is #, ?, @ -> need extra \ in front
    if value and value[0] in "#?@":
        # escape the first char
        first = value[0]
        rest = value[1:]
        return "\\" + _escape_special(first) + _escape_special(rest)
    return _escape_special(value)


def _escape_special(s: str):
    out = []
    for c in s:
        if c == "\\":
            out.append("\\\\")
        elif c == "\n":
            out.append("\\n")
        else:
            out.append(c)
    return "".join(out)
```