<think>
Okay, I need to write a Python function called is_palindrome that checks if a string is a palindrome. But there's a catch: it should consider only letters and digits, ignoring case. So first, I should think about how to process the string.

Hmm, the approach would be to filter out non-alphanumeric characters and convert everything to lowercase. Then check if the resulting string reads the same forwards and backwards. Oh right, for example, "I topi non avevano nipoti" becomes "itopinonavevanonipoti" which is a palindrome.

So the steps are: process the input string by removing any characters that aren't letters or digits, convert to lowercase, then compare it with its reverse. How to do that in Python?

For filtering, I can use a list comprehension or a generator expression with the isalnum() method. Then, create a cleaned string. Then reverse it using slicing [::-1] and compare.

Wait, the function should return True if the cleaned string equals its reverse. So the code would be something like:

def is_palindrome(s: str) -> bool:
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    return cleaned == cleaned[::-1]

Yes, that seems right. Let me test with the example. "I topi non avevano nipoti" becomes "itopinonavevanonipoti", reversed is the same. So it should return True. What about other cases? Like "A man, a plan, a canal: Panama" becomes "amanaplanacanalpanama" which is a palindrome. And "race a car" becomes "raceacar" which is not.

I think that's all. The code is concise and handles the requirements.
</think>

To determine if a string is a palindrome while ignoring non-alphanumeric characters and case differences, we first clean the string by removing any characters that are not letters or digits. We then convert the string to lowercase to ensure case insensitivity. Finally, we check if the cleaned string is equal to its reverse.

```python
def is_palindrome(s: str) -> bool:
    # Clean the string by keeping only alphanumeric characters and converting to lowercase
    cleaned = ''.join(char.lower() for char in s if char.isalnum())
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
```