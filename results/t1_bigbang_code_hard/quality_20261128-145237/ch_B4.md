```python
import re

_ESC = '\\'
_NEWLINE = 'n'
_LITERAL_HASH = '#x'  # placeholder for escaped # in strings/lists? No.

def _encode_value(value):
    """Encode a Python value to the canonical string representation."""
    if isinstance(value, bool):
        return '?true' if value else '?false'
    if isinstance(value, int):
        return '#' + str(value)
    if isinstance(value, list):
        if len(value) == 0:
            return '@'
        items = []
        for v in value:
            s = _encode_value(v)
            # In list items, | is a literal separator, so we must escape | and \
            s = s.replace('\\', '\\\\').replace('|', '\\|')
            items.append(s)
        return '@' + '|'.join(items)
    # str
    s = value
    # Escape backslash and newline
    s = s.replace('\\', '\\\\').replace('\n', '\\n')
    # If after escaping the first char is #, ?, or @, add an extra leading backslash
    if s and s[0] in '#?@':
        s = '\\' + s
    return s


def _decode_value(s):
    """Decode an encoded value string to a Python value. Returns (value, rest_of_string)."""
    if s == '':
        raise ValueError('empty encoded value')
    if s[0] == '#':
        # signed decimal integer
        num_str = s[1:]
        if num_str == '':
            raise ValueError('bad integer')
        try:
            return int(num_str), ''
        except ValueError:
            raise ValueError('bad integer')
    if s.startswith('?'):
        word = s[1:]
        if word == 'true':
            return True, ''
        if word == 'false':
            return False, ''
        raise ValueError('unknown ? word')
    if s[0] == '@':
        rest = s[1:]
        if rest == '':
            return [], ''
        items = []
        # split on unescaped |
        current = []
        i = 0
        while i < len(rest):
            if rest[i] == '\\':
                if i + 1 >= len(rest):
                    raise ValueError('bad escape')
                nxt = rest[i + 1]
                if nxt == '|':
                    current.append('|')
                    i += 2
                elif nxt == '\\':
                    current.append('\\')
                    i += 2
                else:
                    raise ValueError('unknown escape')
            elif rest[i] == '|':
                items.append(''.join(current))
                current = []
                i += 1
            else:
                current.append(rest[i])
                i += 1
        items.append(''.join(current))
        # decode each item
        decoded = []
        for item in items:
            decoded.append(_decode_string(item))
        return decoded, ''
    # plain string
    return _decode_string(s), ''


def _decode_string(s):
    """Decode a string value (no leading type marker)."""
    out = []
    i = 0
    while i < len(s):
        if s[i] == '\\':
            if i + 1 >= len(s):
                raise ValueError('bad escape')
            nxt = s[i + 1]
            if nxt == 'n':
                out.append('\n')
                i += 2
            elif nxt == '\\':
                out.append('\\')
                i += 2
            else:
                raise ValueError('unknown escape')
        else:
            out.append(s[i])
            i += 1
    return ''.join(out)


def parse(text: str) -> list[dict]:
    if text == '':
        return []
    records = []
    lines = text.split('\n')
    current = None
    for line in lines:
        if line == '~~':
            if current is not None:
                records.append(current)
            current = {}
            continue
        if current is None:
            # first line must be a field
            current = {}
        if ' -> ' not in line:
            raise ValueError('field line without ->')
        key, _, value = line.partition(' -> ')
        if not re.fullmatch(r'[A-Za-z_]+', key):
            raise ValueError('bad key')
        val_str = value
        # The value may contain -> ? No, the split on first ' -> ' gives the rest as value.
        # But value could itself contain ' -> '? The spec says key then ' -> ' then encoded value.
        # We split on first occurrence.
        value_parsed, rest = _decode_value(val_str)
        if rest != '':
            raise ValueError('trailing data in value')
        current[key] = value_parsed
    if current is not None:
        records.append(current)
    return records


def dump(records: list[dict]) -> str:
    if not records:
        return ''
    parts = []
    for rec in records:
        fields = []
        for key, value in rec.items():
            fields.append(f'{key} -> {_encode_value(value)}')
        parts.append('\n'.join(fields))
    return '\n~~\n'.join(parts)
```