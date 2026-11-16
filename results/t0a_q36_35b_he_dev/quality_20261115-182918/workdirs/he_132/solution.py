def is_nested(string):
    '''
    Create a function that takes a string as input which contains only square brackets.
    The function should return True if and only if there is a valid subsequence of brackets 
    where at least one bracket in the subsequence is nested.

    is_nested('[[]]') ➞ True
    is_nested('[]]]]]]][[[[[]') ➞ False
    is_nested('[][]') ➞ False
    is_nested('[]') ➞ False
    is_nested('[[][]]') ➞ True
    is_nested('[[]][[') ➞ True
    '''
    # A valid subsequence with at least one nested bracket means:
    # There exists a pair of brackets that are properly matched and contain at least one other bracket inside.
    # In other words, we need to find a substring that is a valid bracket sequence and has depth >= 2 at some point.
    
    # Approach: Use a stack to track bracket positions and find if there's any nested structure.
    # We can track the maximum nesting depth. If at any point the depth reaches 2 or more, 
    # and the overall structure allows for a valid nested subsequence, return True.
    
    # Actually, let's think more carefully:
    # "at least one bracket in the subsequence is nested" means there exists a pair of matching brackets 
    # such that between them there is at least one other bracket (which is also part of the valid subsequence).
    
    # Simpler approach: Check if there's any occurrence of "[[" or "]]" which indicates nesting.
    # But that's not quite right either. Let's use a stack-based approach.
    
    # We'll track the depth as we iterate. If depth ever reaches 2, we have nesting.
    # But we also need to ensure the brackets form a valid subsequence.
    
    # Actually, the key insight: a valid subsequence with nesting exists if and only if 
    # there is at least one pair of brackets that encloses another bracket.
    # This happens when we have "[...]" where "..." contains at least one bracket.
    
    # Let's use a stack to find matching pairs and check if any pair has content.
    
    stack = []
    max_depth = 0
    current_depth = 0
    
    for char in string:
        if char == '[':
            current_depth += 1
            if current_depth > max_depth:
                max_depth = current_depth
            stack.append(current_depth)
        elif char == ']':
            if stack:
                stack.pop()
                current_depth -= 1
    
    # If max_depth >= 2, there is at least one nested bracket
    return max_depth >= 2
