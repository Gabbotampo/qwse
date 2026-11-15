FILE: tool/cli.py
```python
import argparse
import json
import sys

from tool.formatting import format_table

USERS = [{'name': 'ada', 'age': 36}, {'name': 'linus', 'age': 29}]


def main(argv=None, out=sys.stdout) -> int:
    p = argparse.ArgumentParser(prog='tool')
    sub = p.add_subparsers(dest='cmd', required=True)
    users_parser = sub.add_parser('users')
    users_parser.add_argument('--format', choices=['table', 'json'], default='table')
    args = p.parse_args(argv)
    if args.cmd == 'users':
        fmt = args.format
        if fmt == 'json':
            out.write(json.dumps(USERS) + '\n')
        else:
            out.write(format_table(USERS) + '\n')
    return 0
```