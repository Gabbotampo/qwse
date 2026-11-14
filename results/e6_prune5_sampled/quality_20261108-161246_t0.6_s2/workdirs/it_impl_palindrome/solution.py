def is_palindrome(s: str) -> bool:
    # Filter the string to include only alphanumeric characters and convert to lowercase
    filtered = ''.join(char.lower() for char in s if char.isalnum())
    # Compare the filtered string with its reverse
    return filtered == filtered[::-1]
