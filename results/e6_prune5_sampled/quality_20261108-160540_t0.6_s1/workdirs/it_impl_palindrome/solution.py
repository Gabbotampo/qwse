def is_palindrome(s: str) -> bool:
    # Filter out non-alphanumeric characters and convert to lowercase
    filtered = ''.join(c.lower() for c in s if c.isalnum())
    # Check if the filtered string is equal to its reverse
    return filtered == filtered[::-1]
