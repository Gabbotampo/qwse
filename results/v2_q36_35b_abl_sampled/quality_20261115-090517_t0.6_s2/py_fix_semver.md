```python
def semver_cmp(a, b):
    a_parts = list(map(int, a.split('.')))
    b_parts = list(map(int, b.split('.')))
    
    for i in range(max(len(a_parts), len(b_parts))):
        a_val = a_parts[i] if i < len(a_parts) else 0
        b_val = b_parts[i] if i < len(b_parts) else 0
        
        if a_val < b_val:
            return -1
        elif a_val > b_val:
            return 1
    
    return 0
```