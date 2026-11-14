def is_nested(string):
    '''
    Create a function that takes a string as input which contains only square brackets.
    The function should return True if and only if there is a valid subsequence of brackets 
    where at least one bracket in the subsequence is nested.
    '''
    if len(string) < 2:
        return False
    
    # Stack to track opening brackets
    stack = []
    
    for char in string:
        if char == '[':
            stack.append(char)
        elif char == ']':
            if stack:
                stack.pop()
            else:
                # Extra closing bracket, reset stack
                stack = []
    
    # If stack is empty, all brackets were matched properly
    return len(stack) == 0
