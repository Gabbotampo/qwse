### (1) Bug Explanation: Duplicate Task IDs After Deletion

The bug occurs because the `Storage.add()` method assigns `id=len(self.tasks) + 1` when adding a new task. However, when tasks are deleted, the IDs of remaining tasks are not updated. This leads to gaps in the ID sequence, and when new tasks are added, they might reuse an ID that was previously deleted but not assigned to any existing task.

For example:
- Suppose we have tasks with IDs 1, 2, 3.
- Delete task 2 → remaining tasks are 1 and 3.
- Now, adding a new task will assign ID `len(self.tasks) + 1 = 2 + 1 = 3`, which collides with the existing task 3.

**Fix:** To prevent this, we need to reset the IDs of remaining tasks after deletion so that IDs are contiguous and sequential. One way to do this is to reassign IDs when deleting tasks:

```python
def delete(self, task_id):
    self.tasks = [t for t in self.tasks if t.id != task_id]
    # Reset IDs to be contiguous
    for i, t in enumerate(self.tasks, start=1):
        t.id = i
    self._save()
```

Alternatively, we could store the next available ID separately and increment it on each addition, regardless of deletions. This approach avoids gaps but requires tracking the next ID explicitly.

---

### (2) Adding `--format json` Option to `list` Command

To add the `--format json` option to the `list` command, we need to modify the `cmd_list` function and the argument parser. Here are the files that must change:

#### Files to Modify:

1. **`todo/cli.py`**  
   - Update the `argparse` setup for the `list` command to include the `--format json` option.
   - Modify `cmd_list` to handle the JSON format output.

2. **`todo/storage.py`** (optional, but needed if we want to return tasks as dictionaries)  
   - Ensure `all()` returns a list of dictionaries (already done via `to_dict()`).

---

### Changes Required:

#### `todo/cli.py`

```python
import argparse
from todo.storage import Storage

def cmd_list(store, args):
    tasks = store.all()
    if args.format == 'json':
        print(json.dumps([t.to_dict() for t in tasks], indent=2))
    else:
        for t in tasks:
            print(f"{t.id}\t{'x' if t.done else ' '}\t{t.title}")

def cmd_add(store, args):
    t = store.add(args.title)
    print(t.id)

def main(argv=None):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    list_parser = sub.add_parser('list')
    list_parser.add_argument('--format', choices=['json', 'text'], default='text')
    a = sub.add_parser('add'); a.add_argument('title')
    d = sub.add_parser('delete'); d.add_argument('id', type=int)
    args = p.parse_args(argv)
    store = Storage('todo.json')
    {'list': cmd_list, 'add': cmd_add, 'delete': lambda s, a: s.delete(a.id)}[args.cmd](store, args)
```

#### `todo/storage.py` (already compatible)

No changes needed here since `Task.to_dict()` converts tasks to dictionaries.

#### `todo/models.py` (already compatible)

No changes needed since `to_dict()` is correctly implemented.

---

### Summary:

- **Bug Fix:** Update `delete()` to reset task IDs after deletion to avoid duplicates.
- **JSON Format:** Modify `cmd_list` and the `list` parser in `cli.py` to support `--format json`.