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
    
    # First, handle more than 2 consecutive spaces: replace them with '-'
    # We need to replace sequences of 3 or more spaces with a single '-'
    # But we also need to handle the case where there are exactly 2 spaces (keep as underscores)
    # And single spaces (keep as underscores)
    
    # Strategy: 
    # 1. Replace sequences of 3+ spaces with '-'
    # 2. Replace remaining single spaces with '_'
    
    # Use regex to find sequences of 3 or more spaces and replace with '-'
    result = re.sub(r' {3,}', '-', text)
    
    # Now replace remaining single spaces (including double spaces which are now two underscores)
    result = result.replace(' ', '_')
    
    return result
