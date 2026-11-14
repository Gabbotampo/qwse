FILE: tool/cli.py
```python
import argparse
import sys
import json

from tool.formatting import format_table

USERS = [{'name': 'ada', 'age': 36}, {'name': 'linus', 'age': 29}]


def main(argv=None, out=sys.stdout) -> int:
    p = argparse.ArgumentParser(prog='tool')
    sub = p.add_subparsers(dest='cmd', required=True)
    users_parser = sub.add_parser('users')
    users_parser.add_argument('--format', choices=['table', 'json'], default='table')
    args = p.parse_args(argv)
    if args.cmd == 'users':
        if args.format == 'table':
            out.write(format_table(USERS) + '\n')
        elif args.format == 'json':
            out.write(json.dumps(USERS, indent=2) + '\n')
    return 0
```