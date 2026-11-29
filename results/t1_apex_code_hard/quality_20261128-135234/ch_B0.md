```python
import re


def parse(text: str) -> list[dict]:
    records = []
    fields = text.split('\n%%')
    for f in fields:
        if f == '':
            continue
        m = re.fullmatch(r'([A-Za-z_]+) -> (.*)', f)
        if not m:
            raise ValueError(f"bad field line: {f!r}")
        key, enc = m.group(1), m.group(2)
        value = decode_value(enc)
        records.append({key: value})
    return records


def dump(records: list[dict]) -> str:
    parts = []
    for r in records:
        lines = []
        for k, v in r.items():
            lines.append(f"{k} -> {encode_value(v)}")
        parts.append('\n'.join(lines))
    return '\n%%\n'.join(parts)


def decode_value(enc: str):
    if enc == '':
        return ''
    if enc[0] == '#':
        body = enc[1:]
        if body == '':
            raise ValueError(f"bad integer: {enc!r}")
        try:
            return int(body)
        except ValueError:
            raise ValueError(f"bad integer: {enc!r}")
    if enc == '?on':
        return True
    if enc == '?off':
        return False
    if enc[0] == '@':
        items = enc[1:].split(',')
        return [decode_list_item(i) for i in items]
    return decode_string(enc)


def encode_value(v):
    if isinstance(v, int):
        return '#' + str(v)
    if v is True:
        return '?on'
    if v is False:
        return '?off'
    if isinstance(v, list):
        return '@' + ','.join(encode_list_item(i) for i in v)
    return encode_string(v)


def decode_string(s):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError(f"bad escape: {s!r}")
            n = s[i + 1]
            if n == 'n':
                out.append('\n')
            elif n == '\\':
                out.append('\\')
            elif n == ',':
                out.append(',')
            else:
                raise ValueError(f"unknown escape: {s!r}")
            i += 2
        else:
            out.append(c)
            i += 1
    return ''.join(out)


def encode_string(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '\n':
            out.append('\\n')
        elif c == ',':
            out.append('\\,')
        elif c in '#?@':
            out.append('\\' + c)
        else:
            out.append(c)
    return ''.join(out)


def decode_list_item(item):
    if item == '':
        raise ValueError(f"empty list item in {item!r}")
    if '\\' in item:
        return decode_string(item)
    if item[0] in '#?@':
        raise ValueError(f"bad list item: {item!r}")
    return item


def encode_list_item(item):
    if '\\' in item or '\n' in item or ',' in item:
        return encode_string(item)
    if item[0] in '#?@':
        raise ValueError(f"cannot encode list item: {item!r}")
    return item
```