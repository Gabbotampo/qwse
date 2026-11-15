```python
def semver_cmp(a, b):
    parts_a = [int(x) for x in a.split('.')]
    parts_b = [int(x) for x in b.split('.')]
    for i in range(3):
        val_a = parts_a[i] if i < len(parts_a) else 0
        val_b = parts_b[i] if i < len(parts_b) else 0
        if val_a > val_b:
            return 1
        if val_a < val_b:
            return 0
    return 1
```