```python
def parse_duration(s: str) -> int:
    total_seconds = 0
    parts = s.split()
    if len(parts) < 1:
        raise ValueError("empty string")
    for part in parts:
        if not part:
            raise ValueError("empty part")
        num_str, unit = part[0], part[1]
        if len(part) > 2:
            raise ValueError("invalid format")
        if unit not in {'d', 'h', 'm', 's'}:
            raise ValueError(f"invalid unit {unit}")
        if unit == 'd':
            total_seconds += int(num_str) * 86400
        elif unit == 'h':
            total_seconds += int(num_str) * 3600
        elif unit == 'm':
            total_seconds += int(num_str) * 60
        elif unit == 's':
            total_seconds += int(num_str)
    return total_seconds
```