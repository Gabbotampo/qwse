```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError("empty string")
    total_seconds = 0
    parts = s.split()
    if len(parts) < 1:
        raise ValueError("invalid format")
    for part in parts:
        if len(part) < 2:
            raise ValueError("invalid format")
        value = part[:-1]
        unit = part[-1]
        if not value.isdigit():
            raise ValueError("invalid format")
        value = int(value)
        if unit == 'd':
            total_seconds += value * 24 * 3600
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