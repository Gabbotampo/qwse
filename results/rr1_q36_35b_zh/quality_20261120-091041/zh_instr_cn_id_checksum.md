```python
def is_valid_cn_id(s: str) -> bool:
    if not isinstance(s, str):
        return False
    
    if len(s) != 18:
        return False
    
    # Check first 17 characters are digits
    if not s[:17].isdigit():
        return False
    
    # Check last character is digit or X/x
    last_char = s[17]
    if not (last_char.isdigit() or last_char in ('X', 'x')):
        return False
    
    # Weights for the first 17 positions
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    
    # Calculate sum of first 17 digits multiplied by weights
    digit_sum = sum(int(s[i]) * weights[i] for i in range(17))
    
    # Calculate remainder
    remainder = digit_sum % 11
    
    # Map remainder to check code
    check_codes = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    
    expected_check = check_codes[remainder]
    
    # Last character should match expected check code (case-insensitive for X)
    return last_char.upper() == expected_check.upper()
```