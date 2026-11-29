```python
import re

_INT_RE = re.compile(r'[+-]?\d+')


def _decode(s):
    """Decode an escaped string/list-item body into a Python str."""
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\\':
            if i + 1 >= n:
                raise ValueError('dangling escape')
            nxt = s[i + 1]
            if nxt == '\\':
                out.append('\\')
            elif nxt == 'n':
                out.append('\n')
            elif nxt == ',':
                out.append(',')
            elif nxt in '#@?':
                out.append(nxt)
            else:
                raise ValueError('unknown escape')
            i += 2
        else:
            out.append(c)
            i += 1
    return ''.join(out)


def _encode_str(s):
    """Encode a plain string value into its canonical escaped form."""
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '\n':
            out.append('\\n')
        elif c in '#@?':
            out.append('\\' + c)
        else:
            out.append(c)
    return ''.join(out)


def _encode_list(items):
    """Encode a list of non-empty strings into its canonical escaped form."""
    parts = []
    for it in items:
        enc = []
        for c in it:
            if c == '\\':
                enc.append('\\\\')
            elif c == '\n':
                enc.append('\\n')
            elif c == ',':
                enc.append('\\,')
            else:
                enc.append(c)
        parts.append(''.join(enc))
    return '@' + ','.join(parts)


def parse(text):
    records = []
    current = None
    for line in text.split('\n'):
        if line == '%%':
            records.append(current)
            current = None
        else:
            if ' -> ' not in line:
                raise ValueError('field line without -> : %r' % line)
            key, _, enc = line.partition(' -> ')
            if current is None:
                current = {}
            current[key] = _decode_value(enc)
    if current is not None:
        records.append(current)
    return records


def _decode_value(enc):
    if enc == '':
        return ''
    if enc[0] == '#':
        body = enc[1:]
        if not _INT_RE.fullmatch(body):
            raise ValueError('bad integer: %r' % enc)
        return int(body)
    if enc[0] == '?':
        if enc == '?Y':
            return True
        if enc == '?N':
            return False
        raise ValueError('unknown ? word: %r' % enc)
    if enc[0] == '@':
        body = enc[1:]
        if body == '':
            return []
        items = []
        cur = []
        i = 0
        n = len(body)
        while i < n:
            c = body[i]
            if c == '\\':
                if i + 1 >= n:
                    raise ValueError('dangling escape')
                nxt = body[i + 1]
                if nxt == '\\':
                    cur.append('\\')
                elif nxt == 'n':
                    cur.append('\n')
                elif nxt == ',':
                    cur.append(',')
                    i += 2
                    continue
                else:
                    raise ValueError('unknown escape')
                i += 2
            elif c == ',':
                raise ValueError('empty list item')
            else:
                cur.append(c)
                i += 1
            if ''.join(cur) == '':
                raise ValueError('empty list item')
        items.append(''.join(cur))
        return items
    return _decode(enc)


def dump(records):
    lines = []
    for rec in records:
        for key, value in rec.items():
            lines.append(key + ' -> ' + _encode_value(value))
        lines.append('%%')
    if lines and lines[-1] == '%%':
        lines.pop()
    return '\n'.join(lines)


def _encode_value(value):
    if isinstance(value, bool):
        return '?Y' if value else '?N'
    if isinstance(value, int):
        return '#' + str(value)
    if isinstance(value, list):
        return _encode_list(value)
    if isinstance(value, str):
        return _encode_str(value)
    raise ValueError('cannot encode type %r' % type(value))
```