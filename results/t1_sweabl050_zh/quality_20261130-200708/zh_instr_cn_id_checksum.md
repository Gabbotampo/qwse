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
    
    # Weights for the first 17 digits
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    
    # Calculate sum of products
    total = 0
    for i in range(17):
        total += int(s[i]) * weights[i]
    
    # Calculate remainder
    remainder = total % 11
    
    # Map remainder to check code
    check_codes = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    
    expected_check = check_codes[remainder]
    
    # Compare last character (case-insensitive for X)
    return last_char.upper() == expected_check
```