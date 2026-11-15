```python
import re

def parse_duration(s: str) -> int:
    if not s:
        raise ValueError(f"Invalid duration: '{s}'")
    
    # Pattern explanation:
    # ^          : start of string
    # (?:        : non-capturing group for the whole pattern
    #   (d\d+)?  : optional days
    #   (h\d+)?  : optional hours
    #   (m\d+)?  : optional minutes
    #   (s\d+)?  : optional seconds
    # )
    # $          : end of string
    # We need at least one unit, and each unit appears at most once in order.
    
    pattern = r'^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$'
    match = re.match(pattern, s)
    
    if not match:
        raise ValueError(f"Invalid duration: '{s}'")
    
    days, hours, minutes, seconds = match.groups()
    
    # Check that at least one unit is present
    if days is None and hours is None and minutes is None and seconds is None:
        raise ValueError(f"Invalid duration: '{s}'")
    
    total_seconds = 0
    if days is not None:
        total_seconds += int(days) * 86400
    if hours is not None:
        total_seconds += int(hours) * 3600
    if minutes is not None:
        total_seconds += int(minutes) * 60
    if seconds is not None:
        total_seconds += int(seconds)
    
    return total_seconds
```