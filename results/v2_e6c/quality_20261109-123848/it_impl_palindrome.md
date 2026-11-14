To determine if a string is a palindrome, we need to check if it reads the same forwards and backwards, considering only alphanumeric characters and ignoring case. The approach involves:

1. Filtering the string to include only alphanumeric characters.
2. Converting all characters to the same case (lowercase).
3. Comparing the filtered string with its reverse.

Here is the Python function implementing this logic:

```python
def is_palindrome(s: str) -> bool:
    # Filter out non-alphanumeric characters and convert to lowercase
    filtered = ''.join(char.lower() for char in s if char.isalnum())
    # Check if the filtered string is equal to its reverse
    return filtered == filtered[::-1]
```