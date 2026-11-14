Let's break down the two parts of the question.

---

## ✅ **(1) Bug Explanation: Duplicate Task IDs After Deletion**

### **Bug Summary:**
After deleting a task, newly added tasks sometimes get the **same ID** as an existing task.

---

### **Root Cause:**

The issue lies in how the `Storage.add()` method assigns `id` to new tasks.

#### **Problem:**
```python
def add(self, title):
    t = Task(id=len(self.tasks) + 1, title=title, done=False)
    ...
```

This line assigns the `id` as `len(self.tasks) + 1`. However, **this is not the correct way to assign IDs** because it assumes that **all previous IDs are used** and **no IDs are deleted**.

But when a task is deleted, the `id` is not reused. So the `Storage` class **does not track used IDs**, and the `id` is assigned based on the **current number of tasks**, not the **maximum ID used**.

---

### **Example:**

- Task 1 is added → ID = 1
- Task 2 is added → ID = 2
- Task 1 is deleted → ID = 1 is now unused
- Task 3 is added → ID = 3 (not 1)

So far, no problem.

But if you delete task 2, then add a new task, it will get ID = 3 (since `len(self.tasks) + 1 = 2 + 1 = 3`), even though ID 2 is now unused.

So the **bug is that the `id` is assigned based on the current number of tasks**, not the **maximum ID used**.

---

### **Fix:**

To fix this, the `Storage` class should track the **maximum ID used**, and reuse it when tasks are deleted.

#### **Suggested Fix:**

Update the `Storage` class to track the **maximum ID**:

```python
class Storage:
    def __init__(self, path):
        self.path = path
        self.tasks = [Task(**d) for d in json.load(open(path))] if os.path.exists(path) else []
        self.max_id = max(t.id for t in self.tasks) if self.tasks else 0

    def add(self, title):
        t = Task(id=self.max_id + 1, title=title, done=False)
        self.tasks.append(t)
        self.max_id = t.id
        self._save()
        return t
```

This way, the `id` is always the **next available ID**, and deleted IDs are **not reused**.

---

## ✅ **(2) Add `--format json` to `list` Command**

### **Goal:**
Add a `--format json` option to the `list` command.

### **Files to Change:**

| File | Changes |
|------|---------|
| `todo/cli.py` | Add `--format json` to the `list` command |
| `todo/storage.py` | Add a `to_json` method or use `to_dict` |
| `todo/models.py` | No change needed (already has `to_dict`) |

---

### **(2.1) Changes to `todo/cli.py`:**

Update the `list` command to support `--format json`:

```python
def cmd_list(store, args):
    if args.format == 'json':
        print(json.dumps([t.to_dict() for t in store.all()], indent=2))
    else:
        for t in store.all():
            print(f"{t.id}\t{'x' if t.done else ' '}\t{t.title}")
```

Update the `argparse` to support the `--format` option:

```python
p = argparse.ArgumentParser()
sub = p.add_subparsers(dest='cmd', required=True)
sub.add_parser('list')
a = sub.add_parser('add'); a.add_argument('title')
d = sub.add_parser('delete'); d.add_argument('id', type=int)

list_parser = sub.add_parser('list')
list_parser.add_argument('--format', choices=['text', 'json'], default='text')
```

Then, in the main logic:

```python
args = p.parse_args(argv)
store = Storage('todo.json')
cmd = {'list': cmd_list, 'add': cmd_add, 'delete': lambda s, a: s.delete(a.id)}[args.cmd]
cmd(store, args)
```

---

### **(2.2) Changes to `todo/storage.py`:**

You can use the existing `to_dict()` method, so no changes are needed.

---

### **(2.3) Changes to `todo/models.py`:**

No changes needed — `to_dict()` is already defined.

---

## ✅ **Summary of Changes:**

| File | Changes |
|------|---------|
| `todo/cli.py` | Add `--format json` to `list` command |
| `todo/storage.py` | No changes needed (use `to_dict()`) |
| `todo/models.py` | No changes needed |

---

## ✅ **Final Answer:**

### **(1) Bug Explanation:**

The bug is that the `Storage.add()` method assigns `id` as `len(self.tasks) + 1`, which assumes that all previous IDs are used. When tasks are deleted, the `id` is not reused, but the `id` is still assigned based on the current number of tasks, not the **maximum ID used**.

### **(2) Files to Change:**

- `todo/cli.py`: Add `--format json` to the `list` command
- `todo/storage.py`: No changes needed (use `to_dict()` already)
- `todo/models.py`: No changes needed

Let me know if you want the full updated code!