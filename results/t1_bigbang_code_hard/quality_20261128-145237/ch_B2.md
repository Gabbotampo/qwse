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
            continue
        if " -> " not in line:
            raise ValueError(f"bad field line: {line!r}")
        key, _, value = line.partition(" -> ")
        current[key] = _parse_value(value)
    if current:
        records.append(current)
    return records


def _parse_value(s: str):
    if s.startswith("#"):
        rest = s[1:]
        if rest == "":
            return 0
        if rest.startswith("+") or rest.startswith("-"):
            digits = rest[1:]
        else:
            digits = rest
        if not digits:
            raise ValueError(f"bad integer: {s!r}")
        for d in digits:
            if d not in "0123456789":
                raise ValueError(f"bad integer: {s!r}")
        return int(rest, 0) if rest.startswith(("0x", "0X", "0o", "0b")) else int(rest)
    if s.startswith("?"):
        if s == "?Y":
            return True
        if s == "?N":
            return False
        raise ValueError(f"unknown ? word: {s!r}")
    if s.startswith("@"):
        inner = s[1:]
        if inner == "":
            return []
        items = _parse_items(inner)
        return items
    return _parse_string(s)


def _parse_items(s: str):
    items = []
    current = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            if i + 1 >= len(s):
                raise ValueError(f"trailing escape in list: {s!r}")
            nxt = s[i + 1]
            if nxt == ",":
                current.append(",")
                i += 2
                continue
            if nxt == "\\":
                current.append("\\")
                i += 2
                continue
            if nxt == "n":
                current.append("\n")
                i += 2
                continue
            raise ValueError(f"unknown escape in list: {s!r}")
        if c == ",":
            items.append("".join(current))
            current = []
            i += 1
            continue
        current.append(c)
        i += 1
    items.append("".join(current))
    return items


def _parse_string(s: str):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            if i + 1 >= len(s):
                raise ValueError(f"trailing escape in string: {s!r}")
            nxt = s[i + 1]
            if nxt == "\\":
                out.append("\\")
                i += 2
                continue
            if nxt == "n":
                out.append("\n")
                i += 2
                continue
            raise ValueError(f"unknown escape in string: {s!r}")
        out.append(c)
        i += 1
    return "".join(out)


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    parts = []
    for rec in records:
        fields = []
        for key, value in rec.items():
            fields.append(f"{key} -> {_dump_value(value)}")
        parts.append("\n".join(fields))
    return "%%\n".join(parts)


def _dump_value(value):
    if isinstance(value, bool):
        return "?Y" if value else "?N"
    if isinstance(value, int):
        return f"#{value}"
    if isinstance(value, list):
        return "@" + ",".join(_dump_item(item) for item in value)
    return _dump_string(value)


def _dump_item(item):
    s = _dump_string(item)
    # List items never get the extra leading backslash for #, ?, @
    return s


def _dump_string(s):
    out = []
    for c in s:
        if c == "\\":
            out.append("\\\\")
        elif c == "\n":
            out.append("\\n")
        else:
            out.append(c)
    result = "".join(out)
    # If the first character is #, ?, or @, we need an extra leading backslash
    if result and result[0] in "#?@":
        result = "\\" + result
    return result
```