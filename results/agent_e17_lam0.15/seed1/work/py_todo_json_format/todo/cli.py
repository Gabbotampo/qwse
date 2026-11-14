import argparse
import os
import sys
import json

from .models import Task
from .render import render_text
from .storage import Storage


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="todo")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("title")
    a.add_argument("--tag", action="append", default=[])
    dn = sub.add_parser("done")
    dn.add_argument("id", type=int)
    ls = sub.add_parser("list")
    ls.add_argument("--all", action="store_true", help="include completed tasks")
    ls.add_argument("--format", choices=["text", "json"], default="text")
    return p


def main(argv=None, db=None, out=None) -> int:
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    store = Storage(db or os.environ.get("TODO_DB", "todo.json"))
    tasks = store.load()
    if args.cmd == "add":
        t = Task(id=store.next_id(tasks), title=args.title, tags=args.tag)
        tasks.append(t)
        store.save(tasks)
        print(f"added {t.id}", file=out)
    elif args.cmd == "done":
        for t in tasks:
            if t.id == args.id:
                t.done = True
                break
        else:
            print(f"no task {args.id}", file=out)
            return 1
        store.save(tasks)
    elif args.cmd == "list":
        shown = sorted((t for t in tasks if args.all or not t.done), key=lambda t: t.id)
        if args.format == "json":
            tasks_json = [
                {
                    "id": t.id,
                    "title": t.title,
                    "done": t.done,
                    "tags": t.tags
                }
                for t in sorted(shown, key=lambda t: t.id)
            ]
            print(json.dumps(tasks_json), file=out)
        else:
            print(render_text(shown), file=out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
