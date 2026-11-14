```python
def semver_cmp(a, b):
    parts_a = list(map(int, a.split('.')))
    parts_b = list(map(int, b.split('.')))
    
    for i in range(max(len(parts_a), len(parts_b))):
        a_num = parts_a[i] if i < len(parts_a) else 0
        b_num = parts_b[i] if i < len(parts_b) else 0
        
        if a_num > b_num:
            return 1
        elif a_num < b_num:
            return -1
    
    return 0
```