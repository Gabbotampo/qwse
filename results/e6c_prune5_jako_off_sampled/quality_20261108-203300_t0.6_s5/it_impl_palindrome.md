To determine if a string is a palindrome considering only letters and digits and ignoring case, we first filter the string to include only alphanumeric characters and convert all to lowercase. Then, we check if the filtered string is the same forwards and backwards.

```python
def is_palindrome(s: str) -> bool:
    filtered = ''.join(char.lower() for char in s if char.isalnum())
    return filtered == filtered[::-1]
```