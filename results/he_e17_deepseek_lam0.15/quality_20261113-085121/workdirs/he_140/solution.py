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
    result = []
    i = 0
    while i < len(text):
        if text[i] == ' ':
            count = 0
            while i + count < len(text) and text[i + count] == ' ':
                count += 1
            if count > 2:
                result.append('-')
            else:
                result.append('_' * count)
            i += count
        else:
            result.append(text[i])
            i += 1
    return ''.join(result)
