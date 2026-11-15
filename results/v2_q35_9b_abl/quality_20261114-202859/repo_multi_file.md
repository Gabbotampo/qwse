Here are the solutions to your two problems.

### (1) The Bug: "Ghost" IDs

**The Problem:**
In `todo/storage.py`, the `add` method calculates the new ID based on the current length of the list: `id=len(self.tasks) + 1`.

However, the `delete` method removes items from the list but **does not re-index** the remaining items.
1. You have 3 tasks: IDs 1, 2, and 3.
2. You delete the task with ID 2.
3. The list now has 2 items, but their IDs are still 1 and 3 (because the list comprehension only filters, it doesn't shift indices).
4. You add a new task. The code sees `len(self.tasks)` is 2, so it assigns `ID = 3`.
5. Result: The new task has the same ID as the one you just deleted.

**The Fix:**
You need to re-index the list in `delete` so that every task has a sequential ID matching its position in the list.

**Corrected `todo/storage.py`:**

```python
import json, os
from todo.models import Task

class Storage:
    def __init__(self, path):
        self.path = path
        self.tasks = [Task(**d) for d in json.load(open(path))] if os.path.exists(path) else []

    def all(self):
        return list(self.tasks)

    def add(self, title):
        t = Task(id=len(self.tasks) + 1, title=title, done=False)
        self.tasks.append(t)
        self._save()
        return t

    def delete(self, task_id):
        # Filter to find the task
        self.tasks = [t for t in self.tasks if t.id != task_id]
        
        # Re-index the remaining tasks so IDs match their list position
        for i, t in enumerate(self.tasks):
            t.id = i + 1
            
        self._save()

    def _save(self):
        json.dump([t.to_dict() for t in self.tasks], open(self.path, 'w'))
```

---

### (2) Adding `--format json`

To list every file and function that must change, we need to modify the argument parsing to accept a `--format` flag and pass it down to the command functions.

**Files to Change:**
1.  **`todo/cli.py`**: Update `argparse` to handle the format flag and update the command functions to accept and use it.
2.  **`todo/storage.py`**: Update the `all()` method to accept the format argument (so it can return a list of dicts instead of Task objects).

**Code Changes:**

#### 1. `todo/cli.py`
We need to make the `format` argument optional (defaulting to 'text') and pass it to the commands.

```python
import argparse
from todo.storage import Storage

def cmd_list(store, args):
    # Pass 'args.format' to the storage layer
    tasks = store.all(args.format)
    
    if args.format == 'json':
        # If JSON, print the list directly
        print(json.dumps(tasks, indent=2))
    else:
        # Default text format
        for t in tasks:
            print(f"{t.id}\t{'x' if t.done else ' '}\t{t.title}")

def cmd_add(store, args):
    t = store.add(args.title)
    print(t.id)

def cmd_delete(store, args):
    store.delete(args.id)
    print("Deleted") # Optional feedback

def main(argv=None):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    
    # Add --format to the subparser so it applies to all sub-commands
    sub.add_argument('--format', choices=['text', 'json'], default='text')

    sub.add_parser('list')
    a = sub.add_parser('add'); a.add_argument('title')
    d = sub.add_parser('delete'); d.add_argument('id', type=int)
    
    args = p.parse_args(argv)
    store = Storage('todo.json')
    
    # Map commands dynamically
    commands = {
        'list': cmd_list, 
        'add': cmd_add, 
        'delete': cmd_delete
    }
    
    commands[args.cmd](store, args)
```

#### 2. `todo/storage.py`
Update `all()` to accept the format string. If it's JSON, convert tasks to dicts; otherwise, return the objects.

```python
import json, os
from todo.models import Task

class Storage:
    def __init__(self, path):
        self.path = path
        self.tasks = [Task(**d) for d in json.load(open(path))] if os.path.exists(path) else []

    def all(self, fmt='text'):
        # If format is 'json', return a list of dicts
        if fmt == 'json':
            return [t.to_dict() for t in self.tasks]
        # Otherwise return the Task objects
        return list(self.tasks)

    def add(self, title):
        t = Task(id=len(self.tasks) + 1, title=title, done=False)
        self.tasks.append(t)
        self._save()
        return t

    def delete(self, task_id):
        self.tasks = [t for t in self.tasks if t.id != task_id]
        
        # Re-index logic from part 1
        for i, t in enumerate(self.tasks):
            t.id = i + 1
            
        self._save()

    def _save(self):
        json.dump([t.to_dict() for t in self.tasks], open(self.path, 'w'))
```

*(Note: Don't forget to import `json` in `cli.py` if you haven't already, though it's often imported implicitly or at the top).*