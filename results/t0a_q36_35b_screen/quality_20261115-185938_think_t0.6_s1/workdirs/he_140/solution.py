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
    import re
    
    # First, replace more than 2 consecutive spaces with '-'
    # We need to handle sequences of spaces that are > 2
    # Replace sequences of 3 or more spaces with '-'
    text = re.sub(r' {3,}', '-', text)
    
    # Now replace remaining single spaces with underscores
    text = text.replace(' ', '_')
    
    return text
