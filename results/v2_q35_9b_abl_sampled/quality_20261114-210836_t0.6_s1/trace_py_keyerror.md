```python
import json


def load_users(text: str) -> dict[str, int]:
    """Map user name -> age from a JSON list."""
    out = {}
    for u in json.loads(text):
        out[u['name']] = u['age'] if u.get('age') is not None else -1
    return out
```