def count_distinct_characters(string: str) -> int:
    """ Given a string, find out how many distinct characters (regardless of case) does it consist of
    >>> count_distinct_characters('xyzXYZ')
    3
    >>> count_distinct_characters('Jerry')
    4
    """
    # Convert string to lowercase to ignore case differences
    lowercase_string = string.lower()
    # Use set to get distinct characters
    distinct_chars = set(lowercase_string)
    # Return count of distinct characters
    return len(distinct_chars)
