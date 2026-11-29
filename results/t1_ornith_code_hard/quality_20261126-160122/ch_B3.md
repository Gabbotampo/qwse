```python
import re


def _encode_value(value):
    if isinstance(value, bool):
        return "?on" if value else "?off"
    if isinstance(value, int):
        return "#" + str(value)
    if isinstance(value, list):
        if not value:
            return "@"
        return "@" + ";".join(_encode_list_item(item) for item in value)
    return _encode_string(value)


def _encode_string(s):
    out = []
    for ch in s:
        if ch == "^":
            out.append("^^")
        elif ch == "\n":
            out.append("^n")
        else:
            out.append(ch)
    out = "".join(out)
    if out and out[0] in "#?@":
        out = "^" + out
    return out


def _encode_list_item(item):
    out = []
    for ch in item:
        if ch == "^":
            out.append("^^")
        elif ch == "\n":
            out.append("^n")
        elif ch == ";":
            out.append("^;")
        else:
            out.append(ch)
    return "".join(out)


def _decode_string(s):
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "^":
            if i + 1 >= len(s):
                raise ValueError("bad escape")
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
                raise ValueError("bad escape")
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _decode_list(s):
    if s == "":
        return []
    items = []
    cur = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "^":
            if i + 1 >= len(s):
                raise ValueError("bad escape")
            nxt = s[i + 1]
            if nxt == "^":
                cur.append("^")
                i += 2
            elif nxt == "n":
                cur.append("\n")
                i += 2
            elif nxt == ";":
                cur.append(";")
                i += 2
            else:
                raise ValueError("bad escape")
        elif ch == ";":
            items.append("".join(cur))
            cur = []
            i += 1
        else:
            cur.append(ch)
            i += 1
    items.append("".join(cur))
    return items


def parse(text):
    records = []
    if text == "":
        return records
    lines = text.split("\n")
    current = None
    for line in lines:
        if line == "~~":
            if current is not None:
                records.append(current)
            current = None
            continue
        idx = line.find(" -> ")
        if idx == -1:
            raise ValueError("field line without ' -> ': " + repr(line))
        key = line[:idx]
        encoded = line[idx + 4:]
        if not key or not all(c.isalpha() or c == "_" for c in key):
            raise ValueError("bad key: " + repr(key))
        if current is None:
            current = {}
        current[key] = _decode_value(encoded)
    if current is not None:
        records.append(current)
    return records


def _decode_value(encoded):
    if encoded.startswith("#"):
        num = encoded[1:]
        if num == "":
            raise ValueError("bad integer")
        if not re.fullmatch(r"[+-]?\d+", num):
            raise ValueError("bad integer")
        return int(num)
    if encoded.startswith("?"):
        word = encoded[1:]
        if word == "on":
            return True
        if word == "off":
            return False
        raise ValueError("unknown ? word")
    if encoded.startswith("@"):
        return _decode_list(encoded[1:])
    return _decode_string(encoded)


def dump(records):
    if not records:
        return ""
    out_lines = []
    for record in records:
        for key, value in record.items():
            out_lines.append(key + " -> " + _encode_value(value))
    return "\n".join(out_lines)
```