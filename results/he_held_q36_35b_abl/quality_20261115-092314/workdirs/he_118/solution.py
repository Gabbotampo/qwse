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
    if len(word) < 3:
        return ""
    
    vowels = set('aeiouAEIOU')
    
    def is_consonant(c):
        return c.isalpha() and c not in vowels
    
    # Traverse from right to left, starting from index 1 to len(word)-2
    # We need a vowel that is between two consonants.
    # So we look for index i such that word[i] is a vowel, word[i-1] is a consonant, and word[i+1] is a consonant.
    # We want the closest vowel from the right side, meaning the rightmost such vowel.
    
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and is_consonant(word[i - 1]) and is_consonant(word[i + 1]):
            return word[i]
    
    return ""
