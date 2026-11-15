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
    if not text:
        return text
    
    result = []
    i = 0
    n = len(text)
    
    while i < n:
        if text[i] == ' ':
            # Count consecutive spaces
            count = 0
            while i < n and text[i] == ' ':
                count += 1
                i += 1
            
            # If more than 2 consecutive spaces, replace with '-'
            if count > 2:
                result.append('-')
            else:
                # Otherwise replace with '_'
                result.append('_')
        else:
            result.append(text[i])
            i += 1
            
    return ''.join(result)
