FILE: tool/formatting.py
```python
def format_table(rows: list[dict]) -> str:
    if not rows:
        return ''
    cols = list(rows[0])
    lines = ['\t'.join(cols)]
    lines += ['\t'.join(str(r[c]) for c in cols) for r in rows]
    return '\n'.join(lines)

def format_json(rows: list[dict]) -> str:
    return '[' + ','.join([str(r) for r in rows]) + ']'
```

FILE: tool/cli.py
```python
import argparse
import sys

from tool.formatting import format_table, format_json

USERS = [{'name': 'ada', 'age': 36}, {'name': 'linus', 'age': 29}]


def main(argv=None, out=sys.stdout) -> int:
    p = argparse.ArgumentParser(prog='tool')
    sub = p.add_subparsers(dest='cmd', required=True)
    users_parser = sub.add_parser('users')
    users_parser.add_argument('--format', choices=['table', 'json'], default='table')
    args = p.parse_args(argv)
    if args.cmd == 'users':
        if args.format == 'json':
            out.write(format_json(USERS) + '\n')
        else:
            out.write(format_table(USERS) + '\n')
    return 0
```