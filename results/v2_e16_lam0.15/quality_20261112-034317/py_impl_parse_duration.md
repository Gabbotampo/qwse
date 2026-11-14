```python
import re

def parse_duration(s: str) -> int:
    pattern = r'^(\d+)d?(\d+)h?(\d+)m?(\d+)s?$'
    match = re.match(pattern, s)
    if not match:
        raise ValueError("Invalid duration format")
    
    days, hours, minutes, seconds = map(int, match.groups())
    
    if days == 0 and hours == 0 and minutes == 0 and seconds == 0:
        raise ValueError("Duration must have at least one unit")
    
    total_seconds = days * 86400 + hours * 3600 + minutes * 60 + seconds
    return total_seconds
```