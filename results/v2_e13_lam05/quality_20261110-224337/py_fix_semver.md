```python
def semver_cmp(a, b):
    # Split versions into components
    a_parts = list(map(int, a.split('.')))
    b_parts = list(map(int, b.split('.')))
    
    # Compare each component
    for a_part, b_part in zip(a_parts, b_parts):
        if a_part < b_part:
            return -1
        elif a_part > b_part:
            return 1
    
    # If all components are equal, compare lengths
    if len(a_parts) < len(b_parts):
        return -1
    elif len(a_parts) > len(b_parts):
        return 1
    
    # Versions are identical
    return 0
```