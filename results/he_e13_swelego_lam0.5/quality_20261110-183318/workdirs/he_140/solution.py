def fix_spaces(text):
    """
    Given a string text, replace all spaces in it with underscores, 
    and if a string has more than 2 consecutive spaces, 
    then replace all consecutive spaces with - 
    
    fix_spaces("Example") == "Example"
    fix_spaces("Example 1") == "Example_1"
    fix_spaces(" Example 2") == "_Example_2"
    fix_spaces(" Example   3") == "_Example-3"
    """
    # Split the text into words based on spaces
    words = text.split(' ')
    # Filter out empty strings that come from multiple spaces
    words = [word for word in words if word]
    # Join with underscores
    result = '_'.join(words)
    # Replace sequences of more than 2 underscores with '-'
    import re
    result = re.sub(r'_{3,}', '-', result)
    return result
