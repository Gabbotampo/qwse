from typing import List, Optional


def longest(strings: List[str]) -> Optional[str]:
    """ Out of list of strings, return the longest one. Return the first one in case of multiple
    strings of the same length. Return None in case the input list is empty.
    """
    if not strings:
        return None
    max_len = len(strings[0])
    result = strings[0]
    for s in strings[1:]:
        if len(s) > max_len:
            max_len = len(s)
            result = s
    return result
