from collections import Counter

def same_chars(s0: str, s1: str):
    """
    Check if two words have the same characters.
    """
    return Counter(s0) == Counter(s1)
