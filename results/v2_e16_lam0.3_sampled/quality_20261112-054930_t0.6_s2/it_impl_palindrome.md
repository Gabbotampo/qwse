To determine if a string is a palindrome while considering only alphanumeric characters and ignoring case, we first filter out non-alphanumeric characters and convert the string to lowercase. Then, we check if the cleaned string reads the same forwards and backwards.

```python
def is_palindrome(s: str) -> bool:
    # Filter alphanumeric characters and convert to lowercase
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
```