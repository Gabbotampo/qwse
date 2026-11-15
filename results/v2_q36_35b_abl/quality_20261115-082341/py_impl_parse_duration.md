```python
import re

def parse_duration(s: str) -> int:
    if not s:
        raise ValueError(f"Invalid duration: {s!r}")
    
    # Pattern: optional digits followed by unit, in order d, h, m, s
    # Each unit appears at most once, and they must appear in order d, h, m, s
    # At least one unit must be present
    
    pattern = r'^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$'
    match = re.match(pattern, s)
    
    if not match:
        raise ValueError(f"Invalid duration: {s!r}")
    
    days, hours, minutes, seconds = match.groups()
    
    # Check that at least one unit is present
    if all(v is None for v in (days, hours, minutes, seconds)):
        raise ValueError(f"Invalid duration: {s!r}")
    
    # Check that units are in order (no gaps that would imply missing units but we allow gaps)
    # Actually, the regex already ensures order: d, h, m, s
    # But we need to ensure that if a later unit is present, earlier ones can be absent
    # The regex handles this correctly.
    
    # Convert to integers, treating None as 0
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