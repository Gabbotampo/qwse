```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError("empty string")
    total = 0
    parts = s.split()
    if len(parts) < 1:
        raise ValueError("no unit")
    for part in parts:
        if len(part) < 1:
            raise ValueError("empty part")
        num_str, unit = part[0], part[1:]
        if not num_str.isdigit():
            raise ValueError("invalid number")
        num = int(num_str)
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