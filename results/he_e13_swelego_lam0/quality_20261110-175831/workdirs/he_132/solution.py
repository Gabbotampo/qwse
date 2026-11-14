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
    if not string:
        return False

    stack = []
    for char in string:
        if char == '[':
            stack.append(char)
        elif char == ']':
            if not stack:
                return False
            stack.pop()
    
    # If stack is not empty, there are unmatched brackets
    if not stack:
        # Check if there's at least one nested pair
        # We can do this by checking if the minimum depth is at least 2
        min_depth = 0
        current_depth = 0
        for char in string:
            if char == '[':
                current_depth += 1
                if current_depth > min_depth:
                    min_depth = current_depth
            elif char == ']':
                current_depth -= 1
        return min_depth >= 2
    return False
