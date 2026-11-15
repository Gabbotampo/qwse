FILE: `tool/cli.py`
```python
import argparse
import json
import sys

from tool.formatting import format_table

USERS = [{'name': 'ada', 'age': 36}, {'name': 'linus', 'age': 29}]


def main(argv=None, out=sys.stdout) -> int:
    p = argparse.ArgumentParser(prog='tool')
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('users')
    args = p.parse_args(argv)
    if args.cmd == 'users':
        fmt = args.format if hasattr(args, 'format') else 'table'
        if fmt == 'json':
            out.write(json.dumps(USERS) + '\n')
        else:
            out.write(format_table(USERS) + '\n')
    return 0
```

FILE: `tool/formatting.py`
```python
def format_table(rows: list[dict]) -> str:
    if not rows:
        return ''
    cols = list(rows[0])
    lines = ['\t'.join(cols)]
    lines += ['\t'.join(str(r[c]) for c in cols) for r in rows]
    return '\n'.join(lines)

def format_json(rows: list[dict]) -> str:
    return json.dumps(rows)
```