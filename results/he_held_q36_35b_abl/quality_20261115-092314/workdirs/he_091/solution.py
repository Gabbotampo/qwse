import re

def is_bored(S):
    """
    You'll be given a string of words, and your task is to count the number
    of boredoms. A boredom is a sentence that starts with the word "I".
    Sentences are delimited by '.', '?' or '!'.
   
    For example:
    >>> is_bored("Hello world")
    0
    >>> is_bored("The sky is blue. The sun is shining. I love this weather")
    1
    """
    if not S or not S.strip():
        return 0
    
    # Split the string into sentences using '.', '?', '!' as delimiters
    # We need to handle the case where the string ends with a delimiter
    # and also multiple delimiters
    
    # Split by sentence terminators, keeping track of the parts
    sentences = re.split(r'[.?!]', S)
    
    count = 0
    for sentence in sentences:
        # Strip whitespace from the sentence
        stripped = sentence.strip()
        if not stripped:
            continue
        # Check if the sentence starts with "I" as a whole word
        # "I" should be followed by a space or be the entire sentence
        if stripped == "I" or stripped.startswith("I ") or stripped.startswith("I,") or stripped.startswith("I'"):
            count += 1
        elif stripped.startswith("I."):
            # Edge case: sentence is just "I."
            count += 1
    
    return count
