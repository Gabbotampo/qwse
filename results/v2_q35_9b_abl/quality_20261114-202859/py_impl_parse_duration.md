```python
def parse_duration(s: str) -> int:
    if len(s) == 0:
        raise ValueError("Empty string")
    
    total_seconds = 0
    seen_units = set()
    valid_units = {'d', 'h', 'm', 's'}
    
    i = 0
    while i < len(s):
        if s[i].isdigit():
            # Extract the number
            num_start = i
            while i < len(s) and s[i].isdigit():
                i += 1
            num = int(s[num_start:i])
            
            # Check if there's a unit
            if i < len(s) and s[i] in valid_units:
                unit = s[i]
                if unit in seen_units:
                    raise ValueError(f"Duplicate unit '{unit}'")
                seen_units.add(unit)
                
                if unit == 'd':
                    total_seconds += num * 86400
                elif unit == 'h':
                    total_seconds += num * 3600
                elif unit == 'm':
                    total_seconds += num * 60
                elif unit == 's':
                    total_seconds += num
                i += 1
            else:
                # Digit without a unit
                raise ValueError(f"Digit '{num}' without a unit")
        elif s[i] in valid_units:
            # Unit without a preceding number (e.g., "h")
            if s[i] in seen_units:
                raise ValueError(f"Duplicate unit '{s[i]}'")
            seen_units.add(s[i])
            total_seconds += 1
            i += 1
        else:
            # Character not a digit or valid unit (e.g., "1x")
            raise ValueError(f"Unexpected character '{s[i]}'")
    
    # Ensure at least one unit was seen (handled by logic, but good for sanity)
    if len(seen_units) == 0:
        # This case is covered by the digit/unit logic, but if s was just digits, it raises above.
        # If s was just a unit, it adds 1.
        pass
        
    return total_seconds
```