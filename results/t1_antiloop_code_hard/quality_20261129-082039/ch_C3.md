```python
def split_csv(line, sep=","):
    """Split one CSV line. Fields may be quoted with double quotes; inside quotes sep is literal and a
    doubled quote "" is one quote. Unquoted fields are taken verbatim. An unterminated quote raises
    ValueError."""
    fields, cur, i, quoted = [], [], 0, False
    while i < len(line):
        c = line[i]
        if quoted:
            if c == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    cur.append('"')
                    i += 1  # Bug fix 1: skip the next character (the second quote)
                else:
                    quoted = False
            else:
                cur.append(c)
        elif c == '"' and not cur:
            quoted = True
        elif c == sep:
            fields.append("".join(cur))
            cur = []  # Bug fix 2: reset cur after appending a field
        else:
            cur.append(c)
        i += 1
    if quoted:
        raise ValueError("unterminated quote")
    fields.append("".join(cur))
    return fields
```