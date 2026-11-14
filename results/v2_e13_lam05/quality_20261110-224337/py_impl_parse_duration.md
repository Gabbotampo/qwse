```python
def parse_duration(s: str) -> int:
    if not s:
        raise ValueError("Invalid duration string")
    
    # Split the string into parts based on whitespace
    parts = s.split()
    
    total_seconds = 0
    
    # Define the unit multipliers
    unit_multipliers = {
        'd': 86400,  # 24 * 60 * 60
        'h': 3600,   # 60 * 60
        'm': 60,     # minutes
        's': 1       # seconds
    }
    
    # Process each part
    for part in parts:
        # Check if part has valid format (number + unit)
        if not part or len(part) < 2:
            raise ValueError("Invalid duration format")
        
        # Extract the unit (last character)
        unit = part[-1]
        
        # Check if unit is valid
        if unit not in unit_multipliers:
            raise ValueError("Invalid unit")
        
        # Extract the number (everything except last character)
        try:
            num = int(part[:-1])
        except ValueError:
            raise ValueError("Invalid number in duration")
        
        # Add to total seconds
        total_seconds += num * unit_multipliers[unit]
    
    return total_seconds
```