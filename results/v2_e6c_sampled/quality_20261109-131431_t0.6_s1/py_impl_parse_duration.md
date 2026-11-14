```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError("empty string")
    
    total_seconds = 0
    parts = s.split()
    
    if len(parts) < 1:
        raise ValueError("no unit")
    
    for part in parts:
        if not part:
            continue
        num_str, unit = part[0], part[1:]
        if not num_str.isdigit():
            raise ValueError("invalid number")
        num = int(num_str)
        
        if unit == 'd':
            total_seconds += num * 3600 * 24
        elif unit == 'h':
            total_seconds += num * 3600
        elif unit == 'm':
            total_seconds += num * 60
        elif unit == 's':
            total_seconds += num
        else:
            raise ValueError("invalid unit")
    
    return total_seconds
```