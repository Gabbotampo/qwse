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
        if line == "" and not current:
            # blank line only allowed if no records? Actually blank lines not allowed per spec.
            continue
        if " -> " not in line:
            raise ValueError(f"Field line without ' -> ': {line!r}")
        key, value = line.split(" -> ", 1)
        if not re.fullmatch(r"[A-Za-z_]+", key):
            raise ValueError(f"Bad key: {key!r}")
        current[key] = _parse_value(value)
    if current:
        records.append(current)
    return records


def _parse_value(s: str):
    if s.startswith("#"):
        rest = s[1:]
        if rest == "":
            return 0
        if rest.startswith("-"):
            num = rest[1:]
            if num == "":
                raise ValueError(f"Bad integer: {s!r}")
            if not num.isdigit():
                raise ValueError(f"Bad integer: {s!r}")
            return -int(num)
        if rest == "":
            return 0
        if not rest.isdigit():
            raise ValueError(f"Bad integer: {s!r}")
        return int(rest)
    if s.startswith("?"):
        if s == "?on":
            return True
        if s == "?off":
            return False
        raise ValueError(f"Unknown ? word: {s!r}")
    if s.startswith("@"):
        if s == "@":
            return []
        inner = s[1:]
        items = _parse_list_items(inner)
        return items
    return _parse_string(s)


def _parse_list_items(s: str):
    items = []
    i = 0
    current = []
    while i < len(s):
        c = s[i]
        if c == "\\":
            if i + 1 >= len(s):
                raise ValueError(f"Trailing escape in list: {s!r}")
            nxt = s[i + 1]
            if nxt == ",":
                current.append("\\,")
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
            raise ValueError(f"Unknown escape in list: {s[i:i+2]!r}")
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
                raise ValueError(f"Trailing escape in string: {s!r}")
            nxt = s[i + 1]
            if nxt == "\\":
                out.append("\\")
                i += 2
                continue
            if nxt == "n":
                out.append("\n")
                i += 2
                continue
            if nxt in "#?@":
                # This is the extra leading backslash case: \#x -> "#x"
                out.append(nxt)
                i += 2
                continue
            raise ValueError(f"Unknown escape in string: {s[i:i+2]!r}")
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
    if isinstance(value, int):
        return f"#{value}"
    if isinstance(value, bool):
        return "?on" if value else "?off"
    if isinstance(value, list):
        return "@" + ",".join(_dump_list_items(value))
    return _dump_string(value)


def _dump_list_items(items):
    out = []
    for item in items:
        out.append(_dump_string(item))
    return out


def _dump_string(s: str):
    out = []
    for c in s:
        if c == "\\":
            out.append("\\\\")
        elif c == "\n":
            out.append("\\n")
        elif c in "#?@":
            out.append("\\")
            out.append(c)
        else:
            out.append(c)
    return "".join(out)
```