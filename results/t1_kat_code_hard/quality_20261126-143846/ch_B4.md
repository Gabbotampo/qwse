```python
def parse(text: str) -> list[dict]:
    if text == "":
        return []
    
    records = []
    blocks = text.split("~~")
    
    for block in blocks:
        lines = block.split("\n")
        record = {}
        for line in lines:
            if " -> " not in line:
                raise ValueError(f"Invalid field line: {line!r}")
            key, encoded_value = line.split(" -> ", 1)
            record[key] = _decode(encoded_value)
        records.append(record)
    
    return records


def dump(records: list[dict]) -> str:
    if not records:
        return ""
    
    parts = []
    for record in records:
        lines = []
        for key, value in record.items():
            encoded = _encode(value)
            lines.append(f"{key} -> {encoded}")
        parts.append("\n".join(lines))
    
    return "~~\n".join(parts)


def _decode(encoded: str):
    if encoded == "":
        return ""
    
    if encoded.startswith("#"):
        # integer
        try:
            return int(encoded[1:])
        except ValueError:
            raise ValueError(f"Bad integer: {encoded!r}")
    
    if encoded.startswith("?"):
        if encoded == "?true":
            return True
        elif encoded == "?false":
            return False
        else:
            raise ValueError(f"Unknown ? word: {encoded!r}")
    
    if encoded.startswith("@"):
        if encoded == "@":
            return []
        items = encoded[1:].split("|")
        return [_unescape_list_item(item) for item in items]
    
    return _unescape_string(encoded)


def _encode(value):
    if isinstance(value, int):
        return f"#{value}"
    if isinstance(value, bool):
        return "?true" if value else "?false"
    if isinstance(value, list):
        if len(value) == 0:
            return "@"
        items = [_escape_list_item(item) for item in value]
        return "@" + "|".join(items)
    if isinstance(value, str):
        encoded = _escape_string(value)
        # If the first character is #, ?, or @, prepend a backtick
        if encoded and encoded[0] in "#?@":
            encoded = f"`{encoded}"
        return encoded
    raise TypeError(f"Unsupported type: {type(value)}")


def _unescape_string(s: str) -> str:
    result = []
    i = 0
    while i < len(s):
        if s[i] == '`':
            if i + 1 < len(s):
                c = s[i + 1]
                if c == '`':
                    result.append('`')
                elif c == 'n':
                    result.append('\n')
                else:
                    raise ValueError(f"Unknown escape: \\{c}")
                i += 2
            else:
                raise ValueError("Trailing backtick")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _escape_string(s: str) -> str:
    return s.replace('`', '``').replace('\n', '`n')


def _unescape_list_item(s: str) -> str:
    result = []
    i = 0
    while i < len(s):
        if s[i] == '`':
            if i + 1 < len(s):
                c = s[i + 1]
                if c == '`':
                    result.append('`')
                elif c == 'n':
                    result.append('\n')
                elif c == '|':
                    result.append('|')
                else:
                    raise ValueError(f"Unknown escape: \\{c}")
                i += 2
            else:
                raise ValueError("Trailing backtick")
        else:
            result.append(s[i])
            i += 1
    return ''.join(result)


def _escape_list_item(s: str) -> str:
    return s.replace('`', '``').replace('\n', '`n').replace('|', '`|')
```