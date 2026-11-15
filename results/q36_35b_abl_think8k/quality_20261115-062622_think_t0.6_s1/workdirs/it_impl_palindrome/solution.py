def is_palindrome(s: str) -> bool:
    # Initialize two pointers at the start and end of the string
    left, right = 0, len(s) - 1
    
    while left < right:
        # Skip non-alphanumeric characters from the left
        if not s[left].isalnum():
            left += 1
        # Skip non-alphanumeric characters from the right
        elif not s[right].isalnum():
            right -= 1
        # Compare characters in lowercase
        elif s[left].lower() != s[right].lower():
            return False
        else:
            left += 1
            right -= 1
            
    return True
