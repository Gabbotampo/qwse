import re

def is_palindrome(s: str) -> bool:
    # Preprocess the string: remove non-alphanumeric characters and convert to lowercase
    processed = re.sub(r'[^a-zA-Z0-9]', '', s).lower()
    # Check if the processed string is equal to its reverse
    return processed == processed[::-1]
