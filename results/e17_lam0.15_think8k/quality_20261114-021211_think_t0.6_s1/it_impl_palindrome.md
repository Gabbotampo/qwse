<think>
Okay, I need to write a Python function called is_palindrome that checks if a string is a palindrome. The problem says to consider only letters and digits, and ignore case. So first, I should process the input string to remove any non-alphanumeric characters and convert it to lowercase.

Hmm, how to do that? Oh right, I can use the isalnum() method to check each character. Wait, but maybe it's easier to filter out all non-alphanumeric characters first. So I can loop through each character in the string, check if it's alphanumeric, and if so, add it to a new string. Then convert that new string to lowercase.

Once I have the cleaned string, I just need to check if it's the same forwards and backwards. The simplest way is to reverse the string and compare. Like, cleaned_str == cleaned_str[::-1].

Let me think about edge cases. What if the string is empty? Well, an empty string is technically a palindrome. Also, strings with all non-alphanumeric characters should return True because after cleaning, they become empty.

Wait, the example given is "I topi non avevano nipoti". Let me test that. Removing non-alphanumeric: "Itopinonavevanonipoti" then lowercase: "itopinonavevanonipoti". Reversed, it should be the same. So the function should return True.

So the steps are: process the string to keep only alphanumeric, convert to lowercase, then check if it's a palindrome.

Now, coding that. The function will take s as input. First, create a new string by filtering out non-alphanumeric characters. I can use a list comprehension for that: ''.join([c.lower() for c in s if c.isalnum()]).

Wait, no. Because c.isalnum() checks if the character is alphanumeric. So for each character in s, if it's alphanumeric, we take it and convert to lowercase. So the code would be:

cleaned = ''.join(c.lower() for c in s if c.isalnum())

Then check if cleaned == cleaned[::-1].

Yes, that should work. So the function would be:

def is_palindrome(s: str) -> bool:
    cleaned = ''.join(c.lower() for c in s if c.isalnum())
    return cleaned == cleaned[::-1]

That's concise. Let me test with the example. The input "I topi non avevano nipoti" becomes "itopinonavevanonipoti" after cleaning. Reversed, it's the same. So returns True. Another test case: "A man, a plan, a canal: Panama" becomes "amanaplanacanalpanama", which is a palindrome.

What about a string with numbers? Like "A1b2b1A" becomes "a1b2b1a", which reversed is the same. So yes.

I think that's all. The code is straightforward and handles all the cases.
</think>

To determine if a string is a palindrome while ignoring non-alphanumeric characters and case differences, we first clean the string by removing all characters that are not letters or digits. We then convert the remaining characters to lowercase. Finally, we check if the cleaned string reads the same forwards and backwards.

```python
def is_palindrome(s: str) -> bool:
    # Clean the string by removing non-alphanumeric characters and converting to lowercase
    cleaned = ''.join(c.lower() for c in s if c.isalnum())
    # Check if the cleaned string is equal to its reverse
    return cleaned == cleaned[::-1]
```