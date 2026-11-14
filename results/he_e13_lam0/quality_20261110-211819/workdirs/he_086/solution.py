import re

def anti_shuffle(s):
    """
    Write a function that takes a string and returns an ordered version of it.
    Ordered version of string, is a string where all words (separated by space)
    are replaced by a new word where all the characters arranged in
    ascending order based on ascii value.
    Note: You should keep the order of words and blank spaces in the sentence.

    For example:
    anti_shuffle('Hi') returns 'Hi'
    anti_shuffle('hello') returns 'ehllo'
    anti_shuffle('Hello World!!!') returns 'Hello !!!Wdlor'
    """
    def sort_word(word):
        return ''.join(sorted(word))
    
    # Split the string into words and non-word characters
    words = re.findall(r'\S+|\s+', s)
    sorted_words = [sort_word(word) if word.strip() else word for word in words]
    return ''.join(sorted_words)
