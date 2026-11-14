```python
def parse_duration(s: str) -> int:
    total_seconds = 0
    parts = s.split()
    if len(parts) < 1:
        raise ValueError("empty string")
    for part in parts:
        if not part:
            raise ValueError("empty part")
        if part[-1] == 'd':
            total_seconds += int(part[:-1]) * 86400
        elif part[-1] == 'h':
            total_seconds += int(part[:-1]) * 3600
        elif part[-1] == 'm':
            total_seconds += int(part[:-1]) * 60
        elif part[-1] == 's':
            total_seconds += int(part[:-1])
        else:
            raise ValueError("invalid unit")
    return total_seconds
```