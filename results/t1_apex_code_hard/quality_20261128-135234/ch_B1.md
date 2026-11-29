```python
def parse(text: str) -> list[dict]:
    records = []
    if not text:
        return records
    fields = text.split("\n")
    for i, line in enumerate(fields):
        if line == "%%":
            records.append({})
        else:
            if "=" not in line:
                raise ValueError(f"no '=' in field line {i!r}")
            key, value = line.split("=", 1)
            if not key or not key.isalpha() and not all(c.isalpha() or c == "_" for c in key):
                raise ValueError(f"invalid key {key!r}")
            records[-1][key] = decode(value)
    return records


def dump(records: list[dict]) -> str:
    lines = []
    for record in records:
        for key, value in record.items():
            lines.append(key + "=" + encode(value))
        lines.append("%%")
    return "\n".join(lines)


def encode(value):
    if isinstance(value, int):
        return "#" + str(value)
    if value is True:
        return "?true"
    if value is False:
        return "?false"
    if isinstance(value, list):
        if not value:
            return "@"
        return "@" + ";".join(_encode_list_item(v) for v in value)
    return _encode_string(value)


def _encode_string(s):
    out = []
    for c in s:
        if c == "\\":
            out.append("\\\\")
        elif c == "\n":
            out.append("\\n")
        elif c == ";":
            out.append("\\;")
        else:
            out.append(c)
    if out and out[0] in "#?@":
        out.insert(0, "\\")
    return "".join(out)


def _encode_list_item(item):
    out = []
    for c in item:
        if c == "\\":
            out.append("\\\\")
        elif c == "\n":
            out.append("\\n")
        elif c == ";":
            out.append("\\;")
        else:
            out.append(c)
    return "".join(out)


def decode(value):
    if value.startswith("#"):
        rest = value[1:]
        if rest == "":
            raise ValueError(f"bad integer {value!r}")
        try:
            return int(rest)
        except ValueError:
            raise ValueError(f"bad integer {value!r}")
    if value == "?true":
        return True
    if value == "?false":
        return False
    if value.startswith("@"):
        items = value[1:].split(";")
        for it in items:
            if it == "":
                raise ValueError(f"empty list item in {value!r}")
            items[items.index(it)] = _unescape(it, "list item")
        return items
    return _unescape(value, "string")


def _unescape(s, where):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            if i + 1 >= len(s):
                raise ValueError(f"truncated escape in {s!r}")
            n = s[i + 1]
            if n == "\\":
                out.append("\\")
            elif n == "n":
                out.append("\n")
            elif n == ";":
                out.append(";")
            else:
                raise ValueError(f"unknown escape \\{n} in {s!r}")
            i += 2
        else:
            out.append(c)
            i += 1
    if out and out[0] in "#?@" and where == "string":
        out.insert(0, "\\")
    return "".join(out)
```