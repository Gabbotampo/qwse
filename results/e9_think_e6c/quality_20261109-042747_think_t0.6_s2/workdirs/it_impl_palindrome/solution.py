def is_palindrome(s: str) -> bool:
    # Clean the string by removing non-alphanumeric characters and converting to lowercase
    cleaned = ''.join(c.lower() for c in s if c.isalnum())
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
