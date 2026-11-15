```python
def parse_duration(s: str) -> int:
    if len(s) == 0:
        raise ValueError("Empty string")
    
    total_seconds = 0
    seen = set()
    units = {'d': 86400, 'h': 3600, 'm': 60, 's': 1}
    
    i = 0
    while i < len(s):
        if s[i].isdigit():
            start = i
            while i < len(s) and s[i].isdigit():
                i += 1
            value = int(s[start:i])
            
            if i < len(s) and s[i] in units:
                unit = s[i]
                if unit in seen:
                    raise ValueError(f"Duplicate unit '{unit}'")
                seen.add(unit)
                total_seconds += value * units[unit]
                i += 1
            else:
                raise ValueError(f"Digit '{value}' not followed by a unit")
        elif s[i].isalpha():
            unit = s[i]
            if unit in seen:
                raise ValueError(f"Duplicate unit '{unit}'")
            seen.add(unit)
            if unit in units:
                total_seconds += units[unit]
            else:
                raise ValueError(f"Unknown unit '{unit}'")
            i += 1
        else:
            raise ValueError(f"Unexpected character '{s[i]}'")
    
    if len(seen) == 0:
        raise ValueError("At least one unit required")
    
    return total_seconds
```