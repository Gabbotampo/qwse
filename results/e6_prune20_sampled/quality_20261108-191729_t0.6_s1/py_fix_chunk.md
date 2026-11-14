```python
def chunk(items, size, acc=[]):
    for i in range(0, len(items) - size + 1, size):
        acc.append(items[i:i + size])
    return acc
```