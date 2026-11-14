```python
import json


def load_users(text: str) -> dict[str, int]:
    """Map user name -> age from a JSON list."""
    out = {}
    for u in json.loads(text):
        age = u.get('age')
        out[u['name']] = int(age) if isinstance(age, str) else age
    return out
```