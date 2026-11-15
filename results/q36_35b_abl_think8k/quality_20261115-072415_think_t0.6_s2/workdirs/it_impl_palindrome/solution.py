def is_palindrome(s: str) -> bool:
    # Initialize two pointers at the start and end of the string
    left, right = 0, len(s) - 1
    
    while left < right:
        # Advance left pointer past non-alphanumeric characters
        while left < right and not s[left].isalnum():
            left += 1
        # Retreat right pointer past non-alphanumeric characters
        while left < right and not s[right].isalnum():
            right -= 1
            
        # Compare characters case-insensitively
        if s[left].lower() != s[right].lower():
            return False
            
        left += 1
        right -= 1
        
    return True
