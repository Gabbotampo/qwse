```python
def parse_duration(s: str) -> int:
    total = 0
    parts = s.split()
    if len(parts) < 1:
        raise ValueError("empty string")
    for part in parts:
        if not part:
            raise ValueError("empty part")
        num = int(part[:-1])
        unit = part[-1]
        if unit == 'd':
            total += num * 86400
        elif unit == 'h':
            total += num * 3600
        elif unit == 'm':
            total += num * 60
        elif unit == 's':
            total += num
        else:
            raise ValueError(f"invalid unit {unit}")
    return total
```