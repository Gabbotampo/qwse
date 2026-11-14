<think>
Okay, I need to write a Python function called is_palindrome that checks if a string is a palindrome. The requirements are to consider only letters and digits, and ignore case. So first, I should process the input string to remove any non-alphanumeric characters and convert it to lowercase.

Hmm, how to do that? Oh right, I can use a list comprehension or a regex to filter out non-alphanumeric characters. Then, convert the string to lowercase. Once cleaned, check if the string equals its reverse.

Wait, reversing the string can be done with slicing: s[::-1]. So the steps are: preprocess the string, then compare with its reverse.

Let me outline the steps. First, clean the string by removing non-alphanumeric characters. Then convert to lowercase. Then check if the cleaned string is equal to its reverse.

For the preprocessing, maybe using a regex substitution. Like re.sub to replace any character that's not alphanumeric with an empty string. Then lower the case.

So in code: import re, then process s using re.sub(r'[^a-zA-Z0-9]', '', s).lower(). Then check if that string equals its reverse.

Wait, the function should return True if the processed string is a palindrome. So the code would be:

def is_palindrome(s: str) -> bool:
    processed = re.sub(r'[^a-zA-Z0-9]', '', s).lower()
    return processed == processed[::-1]

But need to import re. Oh right, the function will need to import the re module. But the user didn't mention that, so I should include that in the code.

Wait, the user said the code and comments should be in English. So the function will have comments in English.

So the explanation in Italian: the approach is to first clean the string by removing non-alphanumeric characters and convert to lowercase, then check if the cleaned string is equal to its reverse.

Then the code block with the function, importing re, and the processing steps.

Make sure to handle all cases, like empty strings, single characters, etc. The regex will remove all non-alphanumeric, then lower, then reverse.

Yes, that should work. Let me test with the example "I topi non avevano nipoti". After cleaning, it becomes "itopinonavevanonipoti", which reversed is the same. So the function should return True.
</think>

To determine if a string is a palindrome while ignoring non-alphanumeric characters and case, we first preprocess the string by removing all characters that are not letters or digits and converting it to lowercase. After cleaning, we check if the string reads the same forwards and backwards by comparing it to its reverse.

```python
import re

def is_palindrome(s: str) -> bool:
    # Remove non-alphanumeric characters and convert to lowercase
    cleaned = re.sub(r'[^a-zA-Z0-9]', '', s).lower()
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
```