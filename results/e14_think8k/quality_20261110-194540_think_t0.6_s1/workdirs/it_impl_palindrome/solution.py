def is_palindrome(s: str) -> bool:
    # Filter and lowercase the string
    cleaned = [c.lower() for c in s if c.isalnum()]
    # Check if cleaned string equals its reverse
    return cleaned == cleaned[::-1]
