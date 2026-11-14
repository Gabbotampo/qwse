import re

def get_closest_vowel(word):
    """You are given a word. Your task is to find the closest vowel that stands between 
    two consonants from the right side of the word (case sensitive).
    
    Vowels in the beginning and ending doesn't count. Return empty string if you didn't
    find any vowel met the above condition. 

    You may assume that the given string contains English letter only.
    """
    vowels = set('aeiou')
    # Find all vowels that are between two consonants, from the right
    pattern = r'(?<=[^aeiou])([aeiou])(?=[^aeiou])'
    matches = re.finditer(pattern, word)
    # Extract the matched vowels and get the closest one from the right
    closest_vowel = ''
    for match in reversed(matches):
        closest_vowel = match.group(1)
        break
    return closest_vowel
