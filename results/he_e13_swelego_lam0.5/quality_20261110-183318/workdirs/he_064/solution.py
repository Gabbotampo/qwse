import re

FIX = """
Add more test cases.
"""

def vowels_count(s):
    """Write a function vowels_count which takes a string representing
    a string as input and returns the number of vowels in the string.
    Vowels in this case are 'a', 'e', 'i', 'o', 'u'. Here, 'y' is also a
    vowel, but only when it is at the end of the given word.

    Example:
    >>> vowels_count("abcde")
    2
    >>> vowels_count("ACEDY")
    3
    """
    # Count regular vowels (a, e, i, o, u) case-insensitive
    vowels = re.findall(r'[aeiou]', s.lower())
    count = len(vowels)
    
    # Check if 'y' is at the end of the word (case-insensitive)
    if s.lower().endswith('y'):
        count += 1
    
    return count
