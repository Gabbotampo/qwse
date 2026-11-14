```python
def parse_duration(s: str) -> int:
    total_seconds = 0
    units = {'d': 86400, 'h': 3600, 'm': 60, 's': 1}
    seen_units = set()
    
    for unit in 'dhms':
        if unit in s:
            if unit in seen_units:
                raise ValueError("Invalid duration format")
            seen_units.add(unit)
            value = int(s.split(unit)[0])
            total_seconds += value * units[unit]
    
    if not seen_units:
        raise ValueError("Invalid duration format")
    
    return total_seconds
```