### ✅ **(1) Bug Explanation: Duplicate Task IDs After Deletion**

#### **Bug Description:**
After deleting a task, newly added tasks sometimes get the **same ID** as an existing task.

#### **Root Cause:**
The `Storage.add()` method assigns `id = len(self.tasks) + 1`. This logic assumes that the list of tasks is always in order and that deleted tasks are removed from the list. However, **when tasks are deleted**, the `id` of the remaining tasks **does not change**.

For example:
- Tasks: `[1, 2, 3]`
- Delete task `2` → tasks become `[1, 3]`
- Add new task → `id = len(self.tasks) + 1 = 2 + 1 = 3` → new task gets ID `3`, which is already used by the task that was not deleted.

#### **Solution:**
To fix this, the `id` should be assigned based on the **maximum ID in the list**, not the length of the list. This ensures that deleted tasks do not affect the ID assignment of new tasks.

**Fix in `storage.py`:**
```python
def add(self, title):
    t = Task(id=max([t.id for t in self.tasks] or [0]) + 1, title=title, done=False)
    self.tasks.append(t)
    self._save()
    return t
```

---

### ✅ **(2) Adding `--format json` to `list` Command**

#### **Goal:**
Add a `--format json` option to the `list` command so that it outputs tasks in JSON format.

#### **Files to Change:**

1. **`todo/cli.py`** – Add the `--format json` option to the `list` command.
2. **`todo/storage.py`** – Add a method to return tasks as a list of dictionaries.
3. **`todo/models.py`** – Ensure `Task.to_dict()` is correctly implemented.

---

### ✅ **(2.1) Changes to `todo/cli.py`**

Add the `--format json` option to the `list` command:

```python
a = sub.add_parser('add'); a.add_argument('title')
d = sub.add_parser('delete'); d.add_argument('id', type=int)
l = sub.add_parser('list')
l.add_argument('--format', dest='format', action='store', default='text', choices=['text', 'json'])
```

---

### ✅ **(2.2) Changes to `todo/storage.py`**

Add a method to return tasks as a list of dictionaries:

```python
def all_json(self):
    return [t.to_dict() for t in self.tasks]
```

---

### ✅ **(2.3) Changes to `todo/models.py`**

Ensure `to_dict()` is correctly implemented (already correct):

```python
def to_dict(self):
    return asdict(self)
```

---

### ✅ **(2.4) Changes to `todo/cli.py` (final `cmd_list` function)**

Update `cmd_list` to support JSON format:

```python
def cmd_list(store, args):
    if args.format == 'json':
        print(json.dumps(store.all_json(), indent=2))
    else:
        for t in store.all():
            print(f"{t.id}\t{'x' if t.done else ' '}\t{t.title}")
```

---

### ✅ **Summary of Files to Change**

| File              | Changes Needed |
|-------------------|----------------|
| `todo/cli.py`     | Add `--format json` to `list` command, update `cmd_list` to support JSON |
| `todo/storage.py` | Add `all_json()` method to return tasks as JSON |
| `todo/models.py`  | Ensure `to_dict()` is correctly implemented (already correct) |

---

### ✅ **Final Answer Summary**

1. **Bug in `Storage.add()`**:
   - **Cause**: `id = len(self.tasks) + 1` assumes deleted tasks are removed from the list.
   - **Fix**: Use `max([t.id for t in self.tasks] or [0]) + 1` to assign new IDs correctly.

2. **Adding `--format json` to `list`**:
   - Add the `--format` argument to the `list` command.
   - Update `cmd_list()` to support JSON output.
   - Add `all_json()` to `Storage` to return tasks as JSON.
   - Ensure `Task.to_dict()` is correctly implemented.

Let me know if you'd like the full updated code!