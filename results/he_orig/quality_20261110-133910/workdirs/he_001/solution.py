from typing import List
from collections import deque

def separate_paren_groups(paren_string: str) -> List[str]:
    """ Input to this function is a string containing multiple groups of nested parentheses. Your goal is to
    separate those group into separate strings and return the list of those.
    Separate groups are balanced (each open brace is properly closed) and not nested within each other
    Ignore any spaces in the input string.
    >>> separate_paren_groups('( ) (( )) (( )( ))')
    ['()', '(())', '(()())']
    """
    # Remove all spaces from the input string
    paren_string = paren_string.replace(" ", "")
    
    result = []
    stack = deque()
    current_group = []
    
    for char in paren_string:
        if char == '(':
            stack.append(len(current_group))
            current_group.append(char)
        elif char == ')':
            if stack:
                start_index = stack.pop()
                group = ''.join(current_group[start_index:])
                result.append(group)
                current_group = current_group[:start_index]
    
    return result
