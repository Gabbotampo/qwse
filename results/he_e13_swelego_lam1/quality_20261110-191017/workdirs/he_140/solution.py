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
    # Strip leading and trailing whitespace first
    text = text.strip()
    
    # Handle empty string case
    if not text:
        return text
    
    # Convert single spaces to underscores
    text = text.replace(' ', '_')
    
    # Handle multiple consecutive underscores that were originally multiple spaces
    # We need to identify where original multiple spaces occurred
    result = []
    i = 0
    while i < len(text):
        if text[i] == '_':
            # Count consecutive underscores
            j = i
            while j < len(text) and text[j] == '_':
                j += 1
            # If we had more than 2 original spaces, they should become '-'
            # But we need to track the original spacing
            consecutive_count = j - i
            if consecutive_count > 2:
                result.append('-')
            else:
                result.append('_' * consecutive_count)
            i = j
        else:
            result.append(text[i])
            i += 1
    
    return ''.join(result)
