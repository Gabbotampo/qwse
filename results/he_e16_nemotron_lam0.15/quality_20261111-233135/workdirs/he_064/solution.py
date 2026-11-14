import re

FIX = """
Add more test cases.
"""

def vowels_count(s):
    """Write a function vowels_count which takes a string representing
    a word as input and returns the number of vowels in the string.
    Vowels in this case are 'a', 'e', 'i', 'o', 'u'. Here, 'y' is also a
    vowel, but only when it is at the end of the given word.

    Example:
    >>> vowels_count("abcde")
    2
    >>> vowels_count("ACEDY")
    3
    """
    # Convert the string to lowercase for case-insensitive matching
    s_lower = s.lower()
    # Count vowels a, e, i, o, u
    vowel_count = sum(1 for char in s_lower if char in 'aeiou')
    # Check if the last character is 'y' and add 1 if true
    if s_lower.endswith('y'):
        vowel_count += 1
    return vowel_count
