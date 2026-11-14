import re

def select_words(s, n):
    """Given a string s and a natural number n, you have been tasked to implement 
    a function that returns a list of all words from string s that contain exactly 
    n consonants, in order these words appear in the string s.
    If the string s is empty then the function should return an empty list.
    Note: you may assume the input string contains only letters and spaces.
    """
    words = re.split(r'\s+', s.strip())
    result = []
    for word in words:
        consonants = sum(1 for c in word.lower() if c in 'bcdfghjklmnpqrstvwxyz')
        if consonants == n:
            result.append(word)
    return result
