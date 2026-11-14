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
    # Define a regex pattern to match vowels and 'y' at the end
    pattern = r'[aeiou]|y$'
    # Find all matches in the string, ignoring case
    matches = re.findall(pattern, s, re.IGNORECASE)
    # Return the count of matches
    return len(matches)
