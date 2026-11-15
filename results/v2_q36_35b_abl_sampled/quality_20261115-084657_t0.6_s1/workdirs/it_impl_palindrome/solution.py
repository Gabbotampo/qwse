def is_palindrome(s: str) -> bool:
    # Filter only alphanumeric characters and convert to lowercase
    filtered = [char.lower() for char in s if char.isalnum()]
    # Check if the filtered list is equal to its reverse
    return filtered == filtered[::-1]
