def is_palindrome(s: str) -> bool:
    # Remove all non-alphanumeric characters and convert to lowercase
    cleaned = ''.join(c for c in s if c.isalnum()).lower()
    # Compare the cleaned string with its reverse
    return cleaned == cleaned[::-1]
