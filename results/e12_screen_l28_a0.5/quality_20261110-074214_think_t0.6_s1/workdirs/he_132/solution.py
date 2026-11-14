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
    max_depth = 0
    current_depth = 0
    for char in string:
        if char == '[':
            current_depth += 1
            if current_depth > max_depth:
                max_depth = current_depth
        else:
            current_depth -= 1
    return max_depth >= 2
