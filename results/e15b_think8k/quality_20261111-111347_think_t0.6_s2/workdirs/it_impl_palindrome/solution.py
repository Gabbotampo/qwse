def is_palindrome(s: str) -> bool:
    # Normalize the string by converting to lowercase and filtering non-alphanumeric characters
    cleaned = [c.lower() for c in s if c.isalnum()]
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
