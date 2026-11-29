```python
def _decode(s):
    """Decode an escaped string/list-item value into a Python str."""
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\\':
            if i + 1 >= n:
                raise ValueError("dangling escape")
            nxt = s[i + 1]
            if nxt == '\\':
                out.append('\\')
            elif nxt == 'n':
                out.append('\n')
            elif nxt == ';':
                out.append(';')
            elif nxt in '#@?':
                out.append(nxt)
            else:
                raise ValueError("unknown escape")
            i += 2
        else:
            out.append(c)
            i += 1
    return ''.join(out)


def _encode_str(s):
    """Encode a Python str into its canonical escaped form."""
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '\n':
            out.append('\\n')
        elif c == ';':
            out.append('\\;')
        else:
            out.append(c)
    res = ''.join(out)
    if res and res[0] in '#@?':
        res = '\\' + res
    return res


def _decode_value(enc):
    if enc == '':
        return ''
    if enc[0] == '#':
        num = enc[1:]
        if num == '':
            raise ValueError("bad integer")
        if len(num) > 1 and num[0] == '0':
            raise ValueError("bad integer")
        if num[0] in '+-':
            body = num[1:]
            if body == '' or not body.isdigit():
                raise ValueError("bad integer")
        else:
            if num[0] == '0' and len(num) > 1:
                raise ValueError("bad integer")
            if not num.isdigit():
                raise ValueError("bad integer")
        return int(num)
    if enc[0] == '?':
        if enc == '?true':
            return True
        if enc == '?false':
            return False
        raise ValueError("unknown ? word")
    if enc[0] == '@':
        body = enc[1:]
        if body == '':
            return []
        return [_decode_str_item(it) for it in body.split(';')]
    return _decode(enc)


def _decode_str_item(it):
    if it == '':
        raise ValueError("empty list item")
    return _decode(it)


def _encode_value(v):
    if isinstance(v, bool):
        return '?true' if v else '?false'
    if isinstance(v, int):
        return '#' + str(v)
    if isinstance(v, list):
        return '@' + ';'.join(_encode_str_item(it) for it in v)
    if isinstance(v, str):
        return _encode_str(v)
    raise ValueError("unsupported value type")


def _encode_str_item(it):
    if not isinstance(it, str):
        raise ValueError("list items must be strings")
    if it == '':
        raise ValueError("empty list item")
    return _encode_str(it)


def parse(text):
    records = []
    if text == '':
        return records
    lines = text.split('\n')
    cur = None
    for line in lines:
        if line == '%%':
            records.append(cur)
            cur = None
            continue
        eq = line.find('=')
        if eq == -1:
            raise ValueError("field line without '='")
        key = line[:eq]
        if key == '' or any(not (c.isalpha() or c == '_') for c in key):
            raise ValueError("bad key")
        enc = line[eq + 1:]
        cur[key] = _decode_value(enc)
    records.append(cur)
    return records


def dump(records):
    if not records:
        return ''
    out_lines = []
    for rec in records:
        for key, value in rec.items():
            out_lines.append(key + '=' + _encode_value(value))
    return '\n'.join(out_lines)
```