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
    
    # Stack to track opening brackets
    stack = []
    
    for char in string:
        if char == '[':
            stack.append(char)
        elif char == ']':
            if not stack:
                return False  # Unmatched closing bracket
            stack.pop()
    
    # If stack is empty, all brackets were matched
    return len(stack) == 0 and len(string) > 2
