<think>

</think>

```python
def chunk(items, size, acc=None):
    if acc is None:
        acc = []
    for i in range(0, len(items), size):
        acc.append(items[i:i + size])
    return acc
```