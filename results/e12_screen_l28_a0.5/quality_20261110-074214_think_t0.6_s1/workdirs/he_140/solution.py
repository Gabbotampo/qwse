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
    current_space_count = 0
    for char in text:
        if char == ' ':
            current_space_count += 1
        else:
            if current_space_count > 0:
                if current_space_count == 1:
                    result.append('_')
                else:
                    result.append('-')
                current_space_count = 0
            result.append(char)
    if current_space_count > 0:
        if current_space_count == 1:
            result.append('_')
        else:
            result.append('-')
    return ''.join(result)
