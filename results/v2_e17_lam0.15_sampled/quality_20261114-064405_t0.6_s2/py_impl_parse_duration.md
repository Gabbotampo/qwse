```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError("Empty string")
    
    units = {'d': 24 * 60 * 60, 'h': 60 * 60, 'm': 60, 's': 1}
    total = 0
    parts = s.split()
    
    if len(parts) == 0:
        raise ValueError("Invalid format")
    
    for part in parts:
        if len(part) < 2:
            raise ValueError("Invalid format")
        num_str, unit = part[0], part[1]
        if not num_str.isdigit():
            raise ValueError("Invalid format")
        num = int(num_str)
        if unit not in units:
            raise ValueError("Invalid unit")
        total += num * units[unit]
    
    if len(parts) > 4:
        raise ValueError("Too many units")
    
    return total
```