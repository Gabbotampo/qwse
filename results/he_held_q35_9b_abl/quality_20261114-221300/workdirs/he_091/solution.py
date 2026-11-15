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
    import re
    
    # Split the string into sentences based on '.', '?', or '!'
    # We use a regex to split while keeping the delimiters, then strip whitespace
    sentences = re.split(r'[.?!]', S)
    
    count = 0
    for sentence in sentences:
        # Strip leading and trailing whitespace from each sentence
        word = sentence.strip()
        # Check if the word is not empty and starts with "I" (case-sensitive as per examples)
        if word and word[0] == 'I':
            # Ensure the first word is exactly "I" (handle cases like "I." vs "I ")
            # Since we split by punctuation, "I." becomes "I", but "I love" becomes "I"
            # We just need to check if the first token is "I"
            first_word = word.split()[0]
            if first_word == "I":
                count += 1
    
    return count
