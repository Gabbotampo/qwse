To determine if a string is a palindrome, we need to check if it reads the same forward and backward, considering only alphanumeric characters and ignoring case. The approach involves:

1. Filtering the string to include only alphanumeric characters.
2. Converting all characters to the same case (lowercase or uppercase).
3. Checking if the filtered and normalized string is equal to its reverse.

Here's the Python function implementing this approach:

```python
def is_palindrome(s: str) -> bool:
    # Filter out non-alphanumeric characters and convert to lowercase
    filtered = ''.join(char.lower() for char in s if char.isalnum())
    # Check if the filtered string is equal to its reverse
    return filtered == filtered[::-1]
```