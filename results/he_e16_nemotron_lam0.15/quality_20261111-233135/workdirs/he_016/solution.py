from collections import Counter

def count_distinct_characters(string: str) -> int:
    """ Given a string, find out how many distinct characters (regardless of case) does it consist of
    >>> count_distinct_characters('xyzXYZ')
    3
    >>> count_distinct_characters('Jerry')
    4
    """
    # Convert the string to lowercase to ignore case differences
    lower_string = string.lower()
    # Use Counter to count occurrences of each character
    char_counts = Counter(lower_string)
    # The number of distinct characters is the number of keys in the Counter
    return len(char_counts)
