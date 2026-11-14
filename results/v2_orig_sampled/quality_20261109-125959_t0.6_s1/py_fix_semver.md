```python
def semver_cmp(a, b):
    a_parts = list(map(int, a.split('.')))
    b_parts = list(map(int, b.split('.')))
    
    for i in range(max(len(a_parts), len(b_parts))):
        a_num = a_parts[i] if i < len(a_parts) else 0
        b_num = b_parts[i] if i < len(b_parts) else 0
        
        if a_num < b_num:
            return -1
        elif a_num > b_num:
            return 1
    return 0
```