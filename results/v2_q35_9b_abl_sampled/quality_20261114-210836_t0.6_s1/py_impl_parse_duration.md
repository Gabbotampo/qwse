```python
def parse_duration(s: str) -> int:
    units = ['d', 'h', 'm', 's']
    total = 0
    seen = set()
    
    for unit in units:
        if unit in s:
            if unit in seen:
                raise ValueError(f"Duplicate unit '{unit}'")
            idx = s.find(unit)
            num_str = s[:idx]
            if num_str and not num_str.isdigit():
                raise ValueError(f"Invalid number before '{unit}'")
            num = int(num_str) if num_str else 0
            total += num * (60 ** (3 - units.index(unit)))
            seen.add(unit)
            s = s[idx + len(unit):]
    
    if s:
        raise ValueError(f"Unexpected suffix in '{s}'")
    if total == 0:
        raise ValueError("At least one unit required")
    return total
```