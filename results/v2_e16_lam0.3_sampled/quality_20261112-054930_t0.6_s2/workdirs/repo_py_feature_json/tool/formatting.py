def format_table(rows: list[dict]) -> str:
    if not rows:
        return ''
    cols = list(rows[0])
    lines = ['\t'.join(cols)]
    lines += ['\t'.join(str(r[c]) for c in cols) for r in rows]
    return '\n'.join(lines)

def format_json(rows: list[dict]) -> str:
    return '[' + ','.join([str(r) for r in rows]) + ']'
