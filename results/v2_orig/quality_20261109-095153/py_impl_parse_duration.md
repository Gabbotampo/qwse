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
            raise ValueError("empty part")
        
        value_str, unit = part[0], part[1:]
        if not value_str.isdigit():
            raise ValueError("invalid number")
        
        value = int(value_str)
        
        if unit == 'd':
            total_seconds += value * 86400
        elif unit == 'h':
            total_seconds += value * 3600
        elif unit == 'm':
            total_seconds += value * 60
        elif unit == 's':
            total_seconds += value
        else:
            raise ValueError(f"unknown unit: {unit}")
    
    return total_seconds
```