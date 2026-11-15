```python
import json


def load_users(text: str) -> dict[str, int]:
    """Map user name -> age from a JSON list."""
    out = {}
    for u in json.loads(text):
        age = u.get('age', -1)
        if isinstance(age, str):
            age = int(age)
        out[u['name']] = age
    return out
```