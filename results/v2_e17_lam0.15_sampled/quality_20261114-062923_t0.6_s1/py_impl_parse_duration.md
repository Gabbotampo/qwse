```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError("Empty string")
    
    total_seconds = 0
    parts = s.split()
    
    if len(parts) == 0:
        raise ValueError("Invalid format")
    
    for part in parts:
        if len(part) < 2:
            raise ValueError("Invalid format")
        
        value_str, unit = part[0], part[1]
        if not value_str.isdigit():
            raise ValueError("Invalid format")
        
        value = int(value_str)
        if unit == 'd':
            total_seconds += value * 24 * 60 * 60
        elif unit == 'h':
            total_seconds += value * 60 * 60
        elif unit == 'm':
            total_seconds += value * 60
        elif unit == 's':
            total_seconds += value
        else:
            raise ValueError("Invalid unit")
    
    return total_seconds
```