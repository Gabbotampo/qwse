def is_palindrome(s: str) -> bool:
    # Filter alphanumeric characters and convert to lowercase
    processed = ''.join(c.lower() for c in s if c.isalnum())
    # Check if the processed string is equal to its reverse
    return processed == processed[::-1]
