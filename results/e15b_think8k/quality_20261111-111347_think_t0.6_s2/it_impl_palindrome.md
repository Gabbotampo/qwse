<think>
Okay, I need to write a Python function called is_palindrome that checks if a string is a palindrome, considering only letters and digits and ignoring case. Let me think about how to approach this.

First, the function should process the input string. I remember that a palindrome reads the same forwards and backwards. But the string might have other characters like spaces or punctuation, so I need to filter out non-alphanumeric characters. Also, case shouldn't matter, so I should convert the string to all lowercase (or uppercase) first.

So the steps are: 
1. Convert the string to lowercase.
2. Remove all non-alphanumeric characters.
3. Check if the resulting string is equal to its reverse.

How to remove non-alphanumeric? Using a list comprehension or a regex. Maybe using the isalnum() method for each character. So iterate through each character in the string, check if it's alphanumeric, and collect those characters into a new string.

Once I have the cleaned string, I can reverse it and compare. For reversing, slicing with [::-1] is efficient.

Now, implement this in code. The function will take s as input. Process it as described, then return True if the processed string equals its reverse.

Testing the example "I topi non avevano nipoti" should return True. Let's see: after processing, it becomes "itopinonavevanonipoti", which reversed is the same.

Edge cases: empty string (should be True), single character (True), strings with all non-alphanumeric (like "!!!", which would be processed to empty string, so True).

So the code steps:
- Convert s to lowercase.
- Filter out non-alphanumeric characters.
- Reverse the filtered string and compare.

Now, write the code. Use a list comprehension to create the cleaned string. Then compare it to its reverse.

Make sure the function returns a boolean. Also, handle the case where the cleaned string is empty, which is technically a palindrome.

Yes, that should cover it. Now code it.
</think>

To determine if a string is a palindrome while ignoring case and non-alphanumeric characters, we first normalize the string by converting it to lowercase and filtering out any characters that are not letters or digits. We then check if the resulting string reads the same forwards and backwards.

```python
def is_palindrome(s: str) -> bool:
    # Normalize the string by converting to lowercase and filtering non-alphanumeric characters
    cleaned = [c.lower() for c in s if c.isalnum()]
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
```