def how_many_times(string: str, substring: str) -> int:
    """ Find how many times a given substring can be found in the original string. Count overlapping cases.
    >>> how_many_times('', 'a')
    0
    >>> how_many_times('aaa', 'a')
    3
    >>> how_many_times('aaaa', 'aa')
    3
    """
    count = 0
    start = 0
    len_str = len(string)
    len_sub = len(substring)
    
    if len_sub == 0:
        return 0
    
    while start <= len_str - len_sub:
        if string[start:start+len_sub] == substring:
            count += 1
            start += 1
        else:
            start += 1
    return count
