Let's break down the two parts of the question.

---

## **(1) Bug Explanation: Duplicate Task IDs After Deletion**

### **Bug Description**
Users report that after deleting a task, newly added tasks sometimes get the same ID as an existing task.

### **Root Cause**
The issue lies in how the `Storage.add()` method assigns IDs to new tasks.

#### **Problem in `Storage.add()`**
```python
def add(self, title):
    t = Task(id=len(self.tasks) + 1, title=title, done=False)
    self.tasks.append(t)
    self._save()
    return t
```

- The ID is assigned as `len(self.tasks) + 1`.
- However, when tasks are deleted, the `tasks` list is not reindexed.
- So, if a task with ID `3` is deleted, the next task added will get ID `4`, but if another task with ID `3` is added later, it will overwrite the ID.

#### **Example**
- Initial tasks: `[Task(id=1), Task(id=2)]`
- Delete task with ID `2` → `tasks = [Task(id=1)]`
- Add new task → `id = len(tasks) + 1 = 1 + 1 = 2`
- Now, there's a task with ID `2` again.

### **Solution**
To fix this, the ID should be assigned based on the **maximum ID** in the list, not the length of the list.

#### **Fix in `Storage.add()`**
```python
def add(self, title):
    # Find the maximum ID in the current tasks
    max_id = max(t.id for t in self.tasks) if self.tasks else 0
    t = Task(id=max_id + 1, title=title, done=False)
    self.tasks.append(t)
    self._save()
    return t
```

This ensures that even after deletion, the next task gets the next available ID.

---

## **(2) Adding `--format json` to the `list` Command**

### **Goal**
We want to add a `--format json` option to the `list` command so that the output is in JSON format.

### **Files to Change**
We need to modify the following files:

#### **(a) `todo/cli.py`**
- Add the `--format json` option to the `list` command.
- Modify the `cmd_list` function to support JSON output.

#### **(b) `todo/storage.py`**
- No changes needed here, since the `list` command only reads from the storage.

#### **(c) `todo/models.py`**
- No changes needed here, since the `list` command only reads from the storage.

---

### **Changes in `todo/cli.py`**

#### **Step 1: Add `--format json` to the `list` command**
```python
a = sub.add_parser('add'); a.add_argument('title')
l = sub.add_parser('list')
l.add_argument('--format', choices=['text', 'json'], default='text')
```

#### **Step 2: Modify `cmd_list` to support JSON output**
```python
def cmd_list(store, args):
    tasks = store.all()
    if args.format == 'json':
        print(json.dumps([t.to_dict() for t in tasks], indent=2))
    else:
        for t in tasks:
            print(f"{t.id}\t{'x' if t.done else ' '}\t{t.title}")
```

---

### **Summary of Changes**

| File              | Changes Needed |
|-------------------|----------------|
| `todo/cli.py`     | Add `--format json` to `list` command, modify `cmd_list` to support JSON output |
| `todo/storage.py` | No changes needed |
| `todo/models.py`  | No changes needed |

---

### **Final Answer**

#### **(1) Bug Explanation**
The bug occurs because the `Storage.add()` method assigns IDs based on the length of the `tasks` list, not the maximum ID. After deletion, the list is not reindexed, so new tasks can get duplicate IDs.

#### **(2) Files to Change**
- `todo/cli.py`: Add `--format json` to the `list` command and modify `cmd_list` to support JSON output.
- `todo/storage.py`: No changes needed.
- `todo/models.py`: No changes needed.