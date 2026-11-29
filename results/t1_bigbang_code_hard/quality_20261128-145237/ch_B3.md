```python
import re


def parse(text: str) -> list[dict]:
    if text == "":
        return []
    records = []
    current = {}
    for line in text.split("\n"):
        if line == "~~":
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
        num = s[1:]
        if num == "":
            raise ValueError(f"bad integer: {s!r}")
        try:
            return int(num, 0)
        except ValueError:
            raise ValueError(f"bad integer: {s!r}")
    if s.startswith("?"):
        if s == "?on":
            return True
        if s == "?off":
            return False
        raise ValueError(f"unknown ? word: {s!r}")
    if s.startswith("@"):
        return _parse_list(s)
    return _parse_string(s)


def _parse_list(s: str):
    body = s[1:]
    if body == "":
        return []
    items = body.split(";")
    result = []
    for item in items:
        result.append(_parse_string(item))
    return result


def _parse_string(s: str):
    # unescape
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "^":
            if i + 1 >= len(s):
                raise ValueError(f"unknown escape: {s!r}")
            nxt = s[i + 1]
            if nxt == "^":
                out.append("^")
                i += 2
            elif nxt == "n":
                out.append("\n")
                i += 2
            elif nxt == ";":
                out.append(";")
                i += 2
            else:
                raise ValueError(f"unknown escape: {s!r}")
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _encode_value(v):
    if isinstance(v, bool):
        return "?on" if v else "?off"
    if isinstance(v, int):
        return "#" + str(v)
    if isinstance(v, list):
        return "@" + ";".join(_encode_string(x) for x in v)
    return "@" + ""  # empty list
    return _encode_string(v)


def _encode_string(s: str):
    out = []
    for c in s:
        if c == "^":
            out.append("^^")
        elif c == "\n":
            out.append("^n")
        elif c == ";":
            out.append("^;")
        else:
            out.append(c)
    result = "".join(out)
    # if first char is #, ?, or @, add extra ^
    if result and result[0] in "#?@":
        result = "^" + result
    return result


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    parts = []
    for rec in records:
        lines = []
        for key, value in rec.items():
            lines.append(f"{key} -> {_encode_value(value)}")
        parts.append("\n".join(lines))
    return "~~\n".join(parts)
```