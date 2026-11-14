def is_palindrome(s: str) -> bool:
    # Filter alphanumeric characters and convert to lowercase
    cleaned = ''.join(filter(str.isalnum, s)).lower()
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
