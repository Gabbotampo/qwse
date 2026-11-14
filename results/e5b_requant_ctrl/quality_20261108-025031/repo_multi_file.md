Let's break down the two parts of the question.

---

## ✅ **(1) Bug Explanation: Duplicate Task IDs After Deletion**

### **Bug Description:**
Users report that after deleting a task, newly added tasks sometimes get the same ID as an existing task.

### **Root Cause:**
The `Storage.add()` method assigns the `id` as `len(self.tasks) + 1`. This means that the ID is based on the **current number of tasks**, not the **maximum ID** in the list.

When a task is deleted, the `tasks` list is updated, but the `id` of the new task is still calculated as `len(self.tasks) + 1`, which may now be **less than the previous maximum ID**.

### **Example:**
- Initial tasks: `[Task(1), Task(2)]`
- Delete task 1 → `tasks = [Task(2)]`
- Add new task → `id = len(tasks) + 1 = 2`, which is the same as the existing task.

### **Solution:**
To avoid this, the `id` should be assigned based on the **maximum ID** in the list, not the length.

### ✅ **Fix:**
Update the `Storage.add()` method to use the **maximum ID** in the list instead of the length.

```python
def add(self, title):
    max_id = max(t.id for t in self.tasks) if self.tasks else 0
    t = Task(id=max_id + 1, title=title, done=False)
    self.tasks.append(t)
    self._save()
    return t
```

---

## ✅ **(2) Add `--format json` to `list` Command**

### **Goal:**
Add a `--format json` option to the `list` command so that it outputs the list of tasks in JSON format.

### **Files That Must Change:**

| File | Changes |
|------|---------|
| `todo/cli.py` | Add a `--format json` option to the `list` command. |
| `todo/storage.py` | No change needed. |
| `todo/models.py` | No change needed. |

---

### ✅ **Code Changes:**

#### ✅ **`todo/cli.py`**
Update the `list` command to support `--format json`:

```python
import argparse
from todo.storage import Storage

def cmd_list(store, args):
    if args.format == 'json':
        print(json.dumps([t.to_dict() for t in store.all()], indent=2))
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

### ✅ **Summary:**

- **Bug Fix:** The `id` was assigned based on the length of the list, not the maximum ID. This caused duplicate IDs after deletions.
- **New Feature:** Add `--format json` to the `list` command, which requires updating the `cli.py` file to support the new option and format the output accordingly.

Let me know if you'd like the full updated code!