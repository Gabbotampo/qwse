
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
    vowels = {'a', 'e', 'i', 'o', 'u'}
    # Iterate from the end of the word towards the start
    for i in range(len(word)-2, -1, -1):
        if word[i] in vowels:
            # Check if previous and next characters are consonants
            if word[i-1] not in vowels and word[i+1] not in vowels:
                return word[i]
    return ""
