```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError(f"Invalid duration: {s!r}")
    
    # Pattern: optional d, optional h, optional m, optional s
    # Each unit appears at most once, in order: d, h, m, s
    # At least one unit must be present.
    
    import re
    
    # Match the entire string
    # Units can be: d, h, m, s (case-sensitive? The examples are lowercase)
    # Let's assume lowercase as per examples.
    
    pattern = r'^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$'
    match = re.match(pattern, s)
    
    if not match:
        raise ValueError(f"Invalid duration: {s!r}")
    
    # Check that at least one unit is present
    groups = match.groups()
    if all(g is None for g in groups):
        raise ValueError(f"Invalid duration: {s!r}")
    
    days = int(groups[0]) if groups[0] else 0
    hours = int(groups[1]) if groups[1] else 0
    minutes = int(groups[2]) if groups[2] else 0
    seconds = int(groups[3]) if groups[3] else 0
    
    return days * 86400 + hours * 3600 + minutes * 60 + seconds
```