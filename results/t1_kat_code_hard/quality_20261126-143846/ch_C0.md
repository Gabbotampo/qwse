```python
class LRU:
    """Least-recently-used cache with a fixed capacity. get() and put() both count as a use."""

    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.data = {}
        self.order = []          # least recently used first

    def _touch(self, key):
        if key in self.order:
            self.order.remove(key)
        self.order.append(key)

    def get(self, key, default=None):
        if key not in self.data:
            return default
        self._touch(key)
        return self.data[key]

    def put(self, key, value):
        if key in self.data:
            self.data[key] = value
            self._touch(key)
            return
        if len(self.data) >= self.capacity:
            old = self.order.pop(0)
            del self.data[old]
        self.data[key] = value
        self._touch(key)

    def keys(self):
        """Keys from least to most recently used."""
        return list(self.order)
```