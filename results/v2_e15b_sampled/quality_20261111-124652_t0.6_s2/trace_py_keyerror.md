```python
import json


def load_users(text: str) -> dict[str, int]:
    """Map user name -> age from a JSON list."""
    out = {}
    for u in json.loads(text):
        age = u.get('age')
        if age is not None:
            try:
                out[u['name']] = int(age)
            except (ValueError, TypeError):
                out[u['name']] = -1
        else:
            out[u['name']] = -1
    return out
```