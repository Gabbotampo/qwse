import re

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
    tokens = re.findall(r'[^ ]+| +', text)
    result = []
    for token in tokens:
        if token.strip() == '':  # it's a space sequence
            if len(token) > 2:
                result.append('-')
            else:
                result.append('_' * len(token))
        else:
            result.append(token)
    return ''.join(result)
