import re

def get_closest_vowel(word):
    """You are given a word. Your task is to find the closest vowel that stands between 
    two consonants from the right side of the word (case sensitive).
    
    Vowels in the beginning and ending doesn't count. Return empty string if you didn't
    find any vowel met the above condition. 

    You may assume that the given string contains English letter only.
    """
    vowels = set('aeiouAEIOU')
    # Find all vowels that are between two consonants
    matches = re.finditer(r'(?<=[^aeiouAEIOU])([aeiouAEIOU])(?=[^aeiouAEIOU])', word)
    # Get the closest vowel from the right
    closest = ''
    for match in reversed(list(matches)):
        closest = match.group(1)
        break
    return closest
