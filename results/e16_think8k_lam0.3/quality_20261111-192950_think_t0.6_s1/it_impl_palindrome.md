<think>
To solve this problem, we'll process the string by removing non-alphanumeric characters and converting it to lowercase. Then, we'll check if the cleaned string reads the same forwards and backwards. Here's the Python code implementing this approach:

```python
def is_palindrome(s: str) -> bool:
    # Clean the string: keep only alphanumeric characters and convert to lowercase
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
```