<think>
Alright, I need to write a Python function called `is_palindrome` that checks if a string is a palindrome. The requirements are to consider only letters and digits, ignore case, and ignore any non-alphanumeric characters. 

First, I should process the input string. That means removing all characters that are not letters or numbers. Then convert the string to lowercase (or uppercase) to make the comparison case-insensitive. Once cleaned, check if the string reads the same forwards and backwards.

So the steps are: filter the string to keep only alphanumeric characters, convert to lowercase, then compare it to its reverse. 

Now, how to implement this in Python. For filtering, I can use a list comprehension with `isalnum()` method. Then join the filtered characters into a string. Convert to lowercase using `lower()`. Finally, check if the string equals its reverse.

Let me test this logic with the example given: "I topi non avevano nipoti". After filtering and lowercasing, it becomes "itopinonavevanonipoti", which reversed is the same. So it should return True.

Edge cases: empty string (should be True), single character (True), strings with all non-alphanumeric (empty after filtering, so True). Also, case sensitivity: "A man, a plan, a canal: Panama" should be True.

Now, coding this. The function will take a string `s`. Process it step by step. Use `filter(str.isalnum, s)` to get only alphanumeric chars. Then `lower()` to make it all lowercase. Then compare to its reverse.

Putting it all together in one line might be concise. Let me write the code.
</think>

To determine if a string is a palindrome while ignoring non-alphanumeric characters and case differences, we first filter the string to retain only letters and digits, then convert it to lowercase. Finally, we check if the cleaned string matches its reverse.

```python
def is_palindrome(s: str) -> bool:
    # Filter alphanumeric characters and convert to lowercase
    cleaned = ''.join(filter(str.isalnum, s)).lower()
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
```