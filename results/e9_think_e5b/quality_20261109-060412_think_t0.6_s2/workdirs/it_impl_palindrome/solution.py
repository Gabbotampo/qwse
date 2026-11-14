def is_palindrome(s: str) -> bool:
    # Filter alphanumeric characters and convert to lowercase
    processed = ''.join(char.lower() for char in s if char.isalnum())
    # Check if the processed string is equal to its reverse
    return processed == processed[::-1]
