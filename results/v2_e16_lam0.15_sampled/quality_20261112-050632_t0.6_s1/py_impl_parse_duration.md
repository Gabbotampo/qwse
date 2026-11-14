```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError("Empty string")
    
    total_seconds = 0
    parts = s.split()
    
    if len(parts) < 1:
        raise ValueError("Invalid format")
    
    for part in parts:
        if len(part) < 2:
            raise ValueError("Invalid format")
        
        num_str, unit = part[0], part[1]
        if not num_str.isdigit():
            raise ValueError("Invalid format")
        
        num = int(num_str)
        if unit == 'd':
            total_seconds += num * 86400
        elif unit == 'h':
            total_seconds += num * 3600
        elif unit == 'm':
            total_seconds += num * 60
        elif unit == 's':
            total_seconds += num
        else:
            raise ValueError("Invalid unit")
    
    return total_seconds
```