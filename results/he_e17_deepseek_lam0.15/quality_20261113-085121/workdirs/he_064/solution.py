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
    s = s.lower()
    # Count all vowels 'a', 'e', 'i', 'o', 'u'
    vowel_count = len(re.findall(r'[aeiou]', s))
    # Check if 'y' is at the end and add 1 if so
    if s.endswith('y'):
        vowel_count += 1
    return vowel_count
