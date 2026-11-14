<think>
Okay, the user wants a Python function called is_palindrome that checks if a string is a palindrome, considering only letters and digits and ignoring case. Let me think about the approach.

First, I need to process the input string. The function should ignore non-alphanumeric characters, so I'll need to filter those out. Then, convert all characters to lowercase (or uppercase) to make the check case-insensitive.

So the steps are: filter the string to keep only letters and digits, convert to lowercase, then check if the filtered string is equal to its reverse.

How to filter? Using a list comprehension or a generator expression with isalnum() method. Then, convert to lowercase. For reversing, slicing the string with [::-1] is efficient.

Edge cases: empty string? Well, empty is technically a palindrome. But the function should handle it. Also, strings with all non-alphanumeric characters should return True since they're empty after filtering.

Now, code structure: the function takes s as input. Process the string by filtering and converting. Then compare to reversed version.

Let me write the code:

def is_palindrome(s: str) -> bool:
    filtered = [c.lower() for c in s if c.isalnum()]
    return filtered == filtered[::-1]

Wait, that's concise. The list comprehension handles filtering and lowercasing. Then compare the list to its reverse. That should work.

Testing the example "I topi non avevano nipoti" after processing becomes "itopinonavevanonipoti", which reversed is the same. So it should return True.

Another test case: "A man, a plan, a canal: Panama" becomes "amanaplanacanalpanama", which is a palindrome.

What about numbers? Like "12321" should return True. Non-alphanumeric like "123#456" becomes "123456" which reversed is 654321, not same. So function returns False.

Looks good. The code is straightforward and efficient.
</think>

To determine if a string is a palindrome while ignoring non-alphanumeric characters and case differences, we first filter the string to retain only letters and digits, then convert all characters to lowercase. Finally, we check if the filtered string matches its reverse.

```python
def is_palindrome(s: str) -> bool:
    # Filter out non-alphanumeric characters and convert to lowercase
    filtered = [c.lower() for c in s if c.isalnum()]
    # Check if the filtered string is equal to its reverse
    return filtered == filtered[::-1]
```