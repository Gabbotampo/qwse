import re

def get_closest_vowel(word):
    """You are given a word. Your task is to find the closest vowel that stands between 
    two consonants from the right side of the word (case sensitive).
    
    Vowels in the beginning and ending doesn't count. Return empty string if you didn't
    find any vowel met the above condition. 

    You may assume that the given string contains English letter only.

    Example:
    get_closest_vowel("yogurt") ==> "u"
    get_closest_vowel("FULL") ==> "U"
    get_closest_vowel("quick") ==> ""
    get_closest_vowel("ab") ==> ""
    """
    vowels = 'aeiouAEIOU'
    # Find all vowels in the word
    vowel_indices = [i for i, c in enumerate(word) if c in vowels]
    
    # Iterate from the end of the word to find the closest vowel between two consonants
    for i in reversed(range(len(word))):
        if word[i] in vowels:
            # Check if the current vowel is between two consonants
            if i > 0 and i < len(word) - 1 and word[i-1] not in vowels and word[i+1] not in vowels:
                return word[i]
    return ""
