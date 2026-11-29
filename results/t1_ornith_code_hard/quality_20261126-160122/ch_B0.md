```python
import re


def _decode(s: str) -> str:
    """Decode escapes inside a string or list item."""
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            if i + 1 >= n:
                raise ValueError("bad escape at end of string")
            nxt = s[i + 1]
            if nxt == "\\":
                out.append("\\")
            elif nxt == "n":
                out.append("\n")
            elif nxt == ",":
                out.append(",")
            else:
                raise ValueError("unknown escape")
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _decode_value(s: str):
    if s == "":
        return ""
    if s.startswith("#"):
        body = s[1:]
        if body == "":
            raise ValueError("bad integer")
        if not re.fullmatch(r"[+-]?\d+", body):
            raise ValueError("bad integer")
        return int(body)
    if s.startswith("?"):
        word = s[1:]
        if word == "on":
            return True
        if word == "off":
            return False
        raise ValueError("unknown ? word")
    if s.startswith("@"):
        body = s[1:]
        if body == "":
            return []
        items = body.split(",")
        return [_decode(it) for it in items]
    return _decode(s)


def _encode_value(v):
    if isinstance(v, bool):
        return "?on" if v else "?off"
    if isinstance(v, int):
        return "#" + str(v)
    if isinstance(v, list):
        if not v:
            return "@"
        items = []
        for it in v:
            if not isinstance(it, str):
                raise ValueError("list must hold strings")
            enc = ""
            for ch in it:
                if ch == "\\":
                    enc += "\\\\"
                elif ch == "\n":
                    enc += "\\n"
                elif ch == ",":
                    enc += "\\,"
                else:
                    enc += ch
            items.append(enc)
        return "@" + ",".join(items)
    if isinstance(v, str):
        enc = ""
        for ch in v:
            if ch == "\\":
                enc += "\\\\"
            elif ch == "\n":
                enc += "\\n"
            else:
                enc += ch
        if enc and enc[0] in "#@?":
            enc = "\\" + enc
        return enc
    raise ValueError("unsupported value type")


def parse(text: str) -> list[dict]:
    if text == "":
        return []
    lines = text.split("\n")
    records = []
    current = None
    for line in lines:
        if line == "%%":
            if current is None:
                raise ValueError("empty record")
            records.append(current)
            current = None
            continue
        if " -> " not in line:
            raise ValueError("field line without ' -> '")
        key, _, val = line.partition(" -> ")
        if current is None:
            current = {}
        current[key] = _decode_value(val)
    if current is None:
        raise ValueError("empty record")
    records.append(current)
    return records


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    out_lines = []
    for rec in records:
        for key, val in rec.items():
            out_lines.append(key + " -> " + _encode_value(val))
        out_lines.append("%%")
    out_lines.pop()
    return "\n".join(out_lines)
```