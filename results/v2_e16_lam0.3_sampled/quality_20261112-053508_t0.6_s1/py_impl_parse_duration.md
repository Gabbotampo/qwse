```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError("Empty string")
    
    total_seconds = 0
    parts = s.split()
    
    if len(parts) < 1 or len(parts) > 4:
        raise ValueError("Invalid format")
    
    for part in parts:
        if not part.isdigit():
            raise ValueError("Invalid number")
        
        if part == '0':
            continue
        
        unit = part[-1]
        value = int(part[:-1])
        
        if unit == 'd':
            total_seconds += value * 86400
        elif unit == 'h':
            total_seconds += value * 3600
        elif unit == 'm':
            total_seconds += value * 60
        elif unit == 's':
            total_seconds += value
        else:
            raise ValueError(f"Invalid unit: {unit}")
    
    return total_seconds
```