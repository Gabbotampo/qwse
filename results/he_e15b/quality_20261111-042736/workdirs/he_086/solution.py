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
    import re
    words = re.split(r'(\s+)', s)
    ordered_words = []
    for word in words:
        if word.strip() == '':
            ordered_words.append(word)
        else:
            ordered = ''.join(sorted(word))
            ordered_words.append(ordered)
    return ''.join(ordered_words)
