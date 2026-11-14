### (1) **Bug Explanation: Duplicate Task IDs After Deletion**

#### **Bug Description:**
After deleting a task, newly added tasks sometimes get the **same ID** as an existing task.

#### **Root Cause:**
The `Storage.add()` method assigns the `id` as `len(self.tasks) + 1`. However, when tasks are deleted, the `tasks` list is filtered to remove the deleted task, but the `id` of the remaining tasks is **not updated**.

This means that the `id` of the remaining tasks is **not renumbered** after deletion. So, if you delete a task with `id=3`, the next task added will get `id=4`, but if you delete `id=2`, the next task will get `id=3`, which is now available.

#### **Example:**
- Initial tasks: `[id=1, id=2, id=3]`
- Delete `id=2` → tasks are now `[id=1, id=3]`
- Add new task → `id=4` (correct)
- Delete `id=3` → tasks are now `[id=1]`
- Add new task → `id=2` (now correct)
- Delete `id=1` → tasks are now empty
- Add new task → `id=1` (correct)

But if you delete `id=3` and then add a new task, it will get `id=4`, which is correct. However, if you delete `id=2`, the next task will get `id=3`, which is now available.

So the bug is **not in the logic of assigning IDs**, but in the **fact that the IDs are not renumbered** after deletion.

#### **Fix:**
To fix this, the `Storage` class should **reassign IDs** after deletion. One way to do this is to **rebuild the list of tasks with new IDs** after deletion.

Here's a fix for the `Storage` class:

```python
def delete(self, task_id):
    self.tasks = [t for t in self.tasks if t.id != task_id]
    # Reassign IDs after deletion
    for i, t in enumerate(self.tasks):
        t.id = i + 1
    self._save()
```

This ensures that after deletion, the remaining tasks are assigned new IDs starting from `1`.

---

### (2) **Adding `--format json` to `list` Command**

#### **Goal:**
Add a `--format json` option to the `list` command, and list all files and functions that must change.

#### **Files and Functions to Change:**

| File | Function | Description |
|------|----------|-------------|
| `todo/cli.py` | `cmd_list` | Change the output format to JSON when `--format json` is used. |
| `todo/cli.py` | `main` | Add the `--format json` option to the `list` command. |
| `todo/storage.py` | `all` | No change needed. |
| `todo/models.py` | `Task` | No change needed. |

#### **Changes to Make:**

**1. In `todo/cli.py`:**

- Add the `--format json` option to the `list` command.
- Modify `cmd_list` to support JSON output.

```python
def cmd_list(store, args):
    tasks = store.all()
    if args.format == 'json':
        print(json.dumps([task.to_dict() for task in tasks], indent=2))
    else:
        for t in tasks:
            print(f"{t.id}\t{'x' if t.done else ' '}\t{t.title}")
```

- Update the `main` function to handle the `--format` argument.

```python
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

**2. In `todo/storage.py`:**

- No changes needed to `all()` or `Task` class.

**3. In `todo/models.py`:**

- No changes needed to `Task` class.

---

### ✅ Summary

- **Bug Fix:** The `Storage` class should reassign IDs after deletion to avoid duplicate IDs.
- **Feature Addition:** Add `--format json` to the `list` command, which requires changes to `cmd_list` and `main` in `cli.py`.

Let me know if you'd like the full updated code with the fixes!