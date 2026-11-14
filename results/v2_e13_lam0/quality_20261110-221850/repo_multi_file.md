Let's break down the two parts of the question.

---

## ✅ **(1) Bug Explanation: Duplicate Task IDs After Deletion**

### **Bug Description:**
After deleting a task, newly added tasks sometimes get the **same ID** as an existing task.

### **Root Cause:**
The `Storage.add()` method assigns the `id` as `len(self.tasks) + 1`. This means the ID is based on the **current length of the `tasks` list**, not the **maximum ID** in the list.

When a task is deleted, the `tasks` list is filtered to remove the deleted task, but the `id` of the remaining tasks is **not updated**. So, the next task added will get an ID based on the current length of the list, which may skip over some IDs that were previously used and then deleted.

### **Example:**
- Task 1 is added → ID = 1
- Task 2 is added → ID = 2
- Task 1 is deleted → tasks list is now [Task 2]
- Task 3 is added → ID = 3 (correct)
- Task 4 is added → ID = 4 (correct)
- Task 2 is deleted → tasks list is now empty
- Task 5 is added → ID = 1 (incorrect, because the list is empty, so `len(self.tasks) + 1 = 1`)

### **Fix:**
To avoid this, the `id` should be assigned based on the **maximum ID** in the list, not the length. So, the `add()` method should be updated to:

```python
def add(self, title):
    t = Task(id=max([t.id for t in self.tasks] or [0]) + 1, title=title, done=False)
    self.tasks.append(t)
    self._save()
    return t
```

This ensures that even if tasks are deleted, the next task gets the next available ID.

---

## ✅ **(2) Adding `--format json` to the `list` Command**

### **Goal:**
Add a `--format json` option to the `list` command so that the output is in JSON format.

### **Files That Must Change:**

#### ✅ `todo/cli.py`
- Add a `--format` argument to the `list` command.
- Modify the `cmd_list` function to support JSON output.

#### ✅ `todo/storage.py`
- No changes needed unless you want to add more structure to the output.

#### ✅ `todo/models.py`
- No changes needed unless you want to add more structure to the output.

---

### ✅ **File Changes:**

#### `todo/cli.py`
```python
import argparse
from todo.storage import Storage

def cmd_list(store, args):
    if args.format == 'json':
        print(json.dumps([asdict(t) for t in store.all()], indent=2))
    else:
        for t in store.all():
            print(f"{t.id}\t{'x' if t.done else ' '}\t{t.title}")

def cmd_add(store, args):
    t = store.add(args.title)
    print(t.id)

def main(argv=None):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('list')
    a = sub.add_parser('add'); a.add_argument('title')
    d = sub.add_parser('delete'); d.add_argument('id', type=int)
    list_parser = sub.add_parser('list')
    list_parser.add_argument('--format', choices=['text', 'json'], default='text')
    args = p.parse_args(argv)
    store = Storage('todo.json')
    {'list': cmd_list, 'add': cmd_add, 'delete': lambda s, a: s.delete(a.id)}[args.cmd](store, args)
```

---

### ✅ **Summary of Changes:**

| File | Changes |
|------|---------|
| `todo/cli.py` | Add `--format` argument to `list` command, and modify `cmd_list` to support JSON output. |
| `todo/storage.py` | No changes needed. |
| `todo/models.py` | No changes needed. |

---

### ✅ **Optional Enhancement (for better JSON output):**
You can add a `to_json` method to the `Task` class or use `asdict` directly in the `cmd_list` function to format the output as JSON.

---

Let me know if you'd like the full updated code with the fix and JSON format support!