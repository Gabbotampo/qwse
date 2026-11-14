```python
def parse_duration(s: str) -> int:
    total_seconds = 0
    parts = s.split()
    if len(parts) < 1:
        raise ValueError("Empty string")
    for part in parts:
        if len(part) < 2:
            raise ValueError("Invalid unit")
        value = part[:-1]
        unit = part[-1]
        if not value.isdigit():
            raise ValueError("Invalid value")
        value = int(value)
        if unit == 'd':
            total_seconds += value * 86400
        elif unit == 'h':
            total_seconds += value * 3600
        elif unit == 'm':
            total_seconds += value * 60
        elif unit == 's':
            total_seconds += value
        else:
            raise ValueError("Invalid unit")
    return total_seconds
```