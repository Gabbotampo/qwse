```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError("empty string")
    total_seconds = 0
    parts = s.split()
    for part in parts:
        if len(part) < 2:
            raise ValueError("invalid unit")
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
            raise ValueError("invalid unit")
    return total_seconds
```