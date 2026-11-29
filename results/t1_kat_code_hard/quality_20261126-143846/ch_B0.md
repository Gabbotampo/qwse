```python
def parse(text: str) -> list[dict]:
    if text == "":
        return []
    records = []
    blocks = text.split("%%")
    for block in blocks:
        record = {}
        lines = block.split("\n")
        for line in lines:
            if line == "":
                continue
            if " -> " not in line:
                raise ValueError(f"Bad field line: {line!r}")
            key, val = line.split(" -> ", 1)
            record[key] = _parse_value(val)
        records.append(record)
    return records


def _parse_value(s: str):
    if s.startswith("#"):
        return _parse_int(s[1:])
    elif s.startswith("?"):
        return _parse_bool(s)
    elif s.startswith("@"):
        return _parse_list(s[1:])
    else:
        return _unescape(s)


def _parse_int(s: str) -> int:
    try:
        return int(s)
    except ValueError:
        raise ValueError(f"Bad integer: #{s!r}")


def _parse_bool(s: str) -> bool:
    if s == "?on":
        return True
    elif s == "?off":
        return False
    else:
        raise ValueError(f"Unknown ? word: {s!r}")


def _parse_list(s: str) -> list[str]:
    if s == "":
        return []
    items = _split_list_items(s)
    return [_unescape(item) for item in items]


def _split_list_items(s: str) -> list[str]:
    items = []
    current = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError("Trailing backslash in list")
            nc = s[i + 1]
            if nc == ',':
                current.append(',')
                i += 2
            elif nc == '\\':
                current.append('\\')
                i += 2
            else:
                raise ValueError(f"Unknown escape in list: \\{nc}")
        elif c == ',':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(c)
            i += 1
    items.append(''.join(current))
    return items


def _unescape(s: str) -> str:
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError("Trailing backslash in string")
            nc = s[i + 1]
            if nc == '\\':
                result.append('\\')
                i += 2
            elif nc == 'n':
                result.append('\n')
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{nc}")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    parts = []
    for record in records:
        lines = []
        for key, value in record.items():
            lines.append(f"{key} -> {_dump_value(value)}")
        parts.append("\n".join(lines))
    return "%%\n".join(parts)


def _dump_value(value):
    if isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, bool):
        return "?on" if value else "?off"
    elif isinstance(value, list):
        return "@" + ",".join(_dump_list_item(item) for item in value)
    elif isinstance(value, str):
        return _dump_string(value)
    else:
        raise TypeError(f"Unsupported type: {type(value)}")


def _dump_list_item(item: str) -> str:
    # List items: escape \ and ,
    s = item.replace('\\', '\\\\').replace(',', '\\,')
    return s


def _dump_string(s: str) -> str:
    # First escape \ and n
    s = s.replace('\\', '\\\\').replace('\n', '\\n')
    # If the original string's first char is #, ?, or @, add extra \
    # But we need to check the original string, not the escaped one
    # Actually, we need to check the original value's first character
    # Let me re-read: "After escaping, a string value whose first character is #, ? or @"
    # So we check after escaping? No, "whose first character" refers to the value.
    # Let me re-read more carefully: "After escaping, a string value whose first character is #, ?, or @ is written with one extra \ in front"
    # I think this means: after doing the escape processing, if the resulting string starts with #, ?, or @, prepend a \.
    # But that would mean #x becomes \#x, and \\#x (which represents \#x) would become \\\#x?
    # Hmm, let me think again.
    # 
    # Actually, I think the rule is: when dumping a string value, first do the normal escaping,
    # then if the ORIGINAL string's first character is #, ?, or @, prepend a \ to the escaped result.
    # 
    # Wait, re-reading: "After escaping, a string value whose first character is #, ?, or @"
    # This is ambiguous. Let me think about what makes parse(dump(r)) == r work.
    #
    # If the value is "#x", we dump it as "\#x". Then parse("\#x"):
    #   - It doesn't start with #, ?, or @ (it starts with \)
    #   - So it's treated as a string, and _unescape("\#x") = "#x" (since \# is not a recognized escape... wait, it would raise ValueError!)
    #
    # Hmm, that's a problem. Let me re-read the escape rules.
    #
    # "After escaping, a string value whose first character is #, ?, or @ is written with one extra \ in front (the string #x is written \#x); this is the only place where \ may precede #, ?, or @."
    #
    # So \# is a valid escape sequence that produces #. And parse should handle it.
    # 
    # So the flow is:
    # 1. For string values, escape \ to \\ and \n to \n
    # 2. If the original string starts with #, ?, or @, prepend \ to the escaped result
    # 3. When parsing, \# is treated as an escape sequence producing #
    #
    # Let me verify: value = "#x"
    # - Escape: "#x" -> "#x" (no \ or \n to escape)
    # - Starts with #, so prepend \: "\#x"
    # - Parse "\#x": not starting with #, ?, or @, so treat as string. _unescape("\#x") -> \# is escape for #, x is x -> "#x". ✓
    #
    # value = "\\x" (backslash followed by x)
    # - Escape: "\\x" -> "\\\\x"
    # - Starts with \, not #, ?, or @, so no extra \: "\\\\x"
    # - Parse "\\\\x": _unescape -> \\ is escape for \, x is x -> "\\x". ✓
    #
    # value = "a#b"
    # - Escape: "a#b" -> "a#b"
    # - Starts with a, so no extra \: "a#b"
    # - Parse "a#b": not starting with #, ?, or @, so string. _unescape("a#b") = "a#b". ✓
    #
    # value = "?"
    # - Escape: "?" -> "?"
    # - Starts with ?, so prepend \: "\?"
    # - Parse "\?": _unescape("\?") -> \? is escape for ? -> "?". ✓
    #
    # value = "@"
    # - Escape: "@" -> "@"
    # - Starts with @, so prepend \: "\@"
    # - Parse "\@": _unescape("\@") -> \@ is escape for @ -> "@". ✓
    #
    # value = "hello"
    # - Escape: "hello" -> "hello"
    # - Starts with h, no extra \: "hello"
    # - Parse "hello": string, _unescape = "hello". ✓
    #
    # OK so I need to check the ORIGINAL string's first character, not the escaped one.
    pass

    # Let me rewrite _dump_string properly
    escaped = s.replace('\\', '\\\\').replace('\n', '\\n')
    if s and s[0] in '#?@':
        escaped = '\\' + escaped
    return escaped


def _dump_string(s: str) -> str:
    escaped = s.replace('\\', '\\\\').replace('\n', '\\n')
    if s and s[0] in '#?@':
        escaped = '\\' + escaped
    return escaped
```

Wait, I have a duplicate function. Let me fix that and provide the complete clean code.

```python
def parse(text: str) -> list[dict]:
    if text == "":
        return []
    records = []
    blocks = text.split("%%")
    for block in blocks:
        record = {}
        lines = block.split("\n")
        for line in lines:
            if line == "":
                continue
            if " -> " not in line:
                raise ValueError(f"Bad field line: {line!r}")
            key, val = line.split(" -> ", 1)
            record[key] = _parse_value(val)
        records.append(record)
    return records


def _parse_value(s: str):
    if s.startswith("#"):
        return _parse_int(s[1:])
    elif s.startswith("?"):
        return _parse_bool(s)
    elif s.startswith("@"):
        return _parse_list(s[1:])
    else:
        return _unescape(s)


def _parse_int(s: str) -> int:
    try:
        return int(s)
    except ValueError:
        raise ValueError(f"Bad integer: #{s!r}")


def _parse_bool(s: str) -> bool:
    if s == "?on":
        return True
    elif s == "?off":
        return False
    else:
        raise ValueError(f"Unknown ? word: {s!r}")


def _parse_list(s: str) -> list[str]:
    if s == "":
        return []
    items = _split_list_items(s)
    return [_unescape(item) for item in items]


def _split_list_items(s: str) -> list[str]:
    items = []
    current = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError("Trailing backslash in list")
            nc = s[i + 1]
            if nc == ',':
                current.append(',')
                i += 2
            elif nc == '\\':
                current.append('\\')
                i += 2
            else:
                raise ValueError(f"Unknown escape in list: \\{nc}")
        elif c == ',':
            items.append(''.join(current))
            current = []
            i += 1
        else:
            current.append(c)
            i += 1
    items.append(''.join(current))
    return items


def _unescape(s: str) -> str:
    result = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError("Trailing backslash in string")
            nc = s[i + 1]
            if nc == '\\':
                result.append('\\')
                i += 2
            elif nc == 'n':
                result.append('\n')
                i += 2
            elif nc in '#?@':
                result.append(nc)
                i += 2
            else:
                raise ValueError(f"Unknown escape: \\{nc}")
        else:
            result.append(c)
            i += 1
    return ''.join(result)


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    parts = []
    for record in records:
        lines = []
        for key, value in record.items():
            lines.append(f"{key} -> {_dump_value(value)}")
        parts.append("\n".join(lines))
    return "%%\n".join(parts)


def _dump_value(value):
    if isinstance(value, bool):
        return "?on" if value else "?off"
    elif isinstance(value, int):
        return f"#{value}"
    elif isinstance(value, list):
        return "@" + ",".join(_dump_list_item(item) for item in value)
    elif isinstance(value, str):
        return _dump_string(value)
    else:
        raise TypeError(f"Unsupported type: {type(value)}")


def _dump_list_item(item: str) -> str:
    s = item.replace('\\', '\\\\').replace(',', '\\,')
    return s


def _dump_string(s: str) -> str:
    escaped = s.replace('\\', '\\\\').replace('\n', '\\n')
    if s and s[0] in '#?@':
        escaped = '\\' + escaped
    return escaped
```