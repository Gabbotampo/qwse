```python
def parse_duration(s: str) -> int:
    import re
    match = re.fullmatch(r'(\d+)d?(\d+)h?(\d+)m?(\d+)s?', s)
    if not match:
        raise ValueError
    total = 0
    total += int(match.group(1)) * 86400 if match.group(1) else 0
    total += int(match.group(2)) * 3600 if match.group(2) else 0
    total += int(match.group(3)) * 60 if match.group(3) else 0
    total += int(match.group(4)) if match.group(4) else 0
    return total
```