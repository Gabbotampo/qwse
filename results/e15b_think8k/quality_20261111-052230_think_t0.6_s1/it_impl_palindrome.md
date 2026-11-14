<think>
Okay, I need to write a Python function called is_palindrome that checks if a string is a palindrome, considering only letters and digits and ignoring case. Let me think about how to approach this.

First, the user mentioned that the string "I topi non avevano nipoti" is a palindrome. So, I need to process the string by removing all non-alphanumeric characters and convert everything to lowercase (or uppercase) to make the comparison case-insensitive.

So the steps would be:
1. Preprocess the input string by filtering out non-alphanumeric characters.
2. Convert the filtered string to all lowercase (or uppercase) to ignore case.
3. Check if the processed string is equal to its reverse.

For preprocessing, I can use a list comprehension or a regex. Using regex might be more efficient. The regex pattern [^a-zA-Z0-9] will match any non-alphanumeric character. Then, using re.sub to replace those with empty string.

Once the string is cleaned, convert it to lowercase. Then compare it to its reverse. The reverse can be done by slicing the string with [::-1].

So the function will take the string s, process it, and return True if the processed string equals its reverse.

Now, coding this. Import re, then define the function. Inside, process the string with re.sub, convert to lowercase, then check if it's equal to the reversed version.

Wait, the user said to ignore case, so converting to lowercase is correct. Also, the function should return a boolean.

Testing the example: "I topi non avevano nipoti" becomes "itopinonavevanonipoti", which reversed is the same. So the function should return True.

Edge cases: empty string (should return True), single character (True), strings with mixed cases and symbols.

Make sure the code is in English comments and the function is properly structured.
</think>

To determine if a string is a palindrome while ignoring non-alphanumeric characters and case, we first preprocess the string by removing all characters that are not letters or digits and converting the remaining characters to lowercase. After this preprocessing, we check if the resulting string is equal to its reverse.

```python
import re

def is_palindrome(s: str) -> bool:
    # Preprocess the string: remove non-alphanumeric characters and convert to lowercase
    processed = re.sub(r'[^a-zA-Z0-9]', '', s).lower()
    # Check if the processed string is equal to its reverse
    return processed == processed[::-1]
```