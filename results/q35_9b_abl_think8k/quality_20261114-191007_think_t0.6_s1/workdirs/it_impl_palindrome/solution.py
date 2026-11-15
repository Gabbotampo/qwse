def is_palindrome(s: str) -> bool:
    # Filter alphanumeric characters and normalize case
    cleaned = [char.lower() for char in s if char.isalnum()]
    # Compare the list with its reverse version
    return cleaned == cleaned[::-1]
