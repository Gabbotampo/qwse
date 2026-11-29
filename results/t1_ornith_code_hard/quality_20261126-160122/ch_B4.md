```python
def parse(text: str) -> list[dict]:
    if text == "":
        return []
    lines = text.split("\n")
    records: list[dict] = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if line == "~~":
            i += 1
            continue
        if i + 1 < n and lines[i + 1] == "~~":
            i += 2
            continue
        if " -> " not in line:
            raise ValueError("field line without ' -> ': %r" % line)
        key, _, enc = line.partition(" -> ")
        value = _decode(enc)
        records.append({key: value})
        i += 1
    return records


def _decode(enc: str):
    if enc.startswith("#"):
        return _decode_int(enc[1:])
    if enc.startswith("?"):
        word = enc[1:]
        if word == "true":
            return True
        if word == "false":
            return False
        raise ValueError("unknown ? word: %r" % enc)
    if enc.startswith("@"):
        body = enc[1:]
        if body == "":
            return []
        return [_decode_item(p) for p in body.split("|")]
    return _decode_str(enc)


def _decode_int(s: str):
    if s == "":
        raise ValueError("bad integer: #")
    neg = False
    if s[0] == "-":
        neg = True
        s = s[1:]
    elif s[0] == "+":
        s = s[1:]
    if s == "":
        raise ValueError("bad integer: #")
    if not s.isdigit():
        raise ValueError("bad integer: #%s" % s)
    return -int(s) if neg else int(s)


def _decode_str(s: str):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == "`":
            if i + 1 >= n:
                raise ValueError("dangling escape in %r" % s)
            nxt = s[i + 1]
            if nxt == "`":
                out.append("`")
            elif nxt == "n":
                out.append("\n")
            else:
                raise ValueError("unknown escape in %r" % s)
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _decode_item(s: str):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == "`":
            if i + 1 >= n:
                raise ValueError("dangling escape in %r" % s)
            nxt = s[i + 1]
            if nxt == "`":
                out.append("`")
            elif nxt == "n":
                out.append("\n")
            elif nxt == "|":
                out.append("|")
            else:
                raise ValueError("unknown escape in %r" % s)
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def dump(records: list[dict]) -> str:
    parts = []
    for rec in records:
        rec_lines = []
        for key, value in rec.items():
            rec_lines.append("%s -> %s" % (key, _encode(value)))
        parts.append("\n".join(rec_lines))
    return "~~\n".join(parts)


def _encode(value):
    if isinstance(value, bool):
        return "?true" if value else "?false"
    if isinstance(value, int):
        return "#" + str(value)
    if isinstance(value, list):
        return "@" + "|".join(_encode_item(v) for v in value)
    if isinstance(value, str):
        return _encode_str(value)
    raise ValueError("cannot encode value: %r" % (value,))


def _encode_str(s: str):
    out = []
    for c in s:
        if c == "`":
            out.append("``")
        elif c == "\n":
            out.append("`n")
        else:
            out.append(c)
    result = "".join(out)
    if result and result[0] in "#@?":
        result = "`" + result
    return result


def _encode_item(s: str):
    out = []
    for c in s:
        if c == "`":
            out.append("``")
        elif c == "\n":
            out.append("`n")
        elif c == "|":
            out.append("`|")
        else:
            out.append(c)
    return "".join(out)
```