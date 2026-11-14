from typing import List
from itertools import groupby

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
    
    # Initialize a list to hold the result
    result = []
    
    # Initialize a counter for the balance of parentheses
    balance = 0
    
    # Initialize a list to hold the current group
    current_group = []
    
    # Iterate over each character in the string
    for char in paren_string:
        if char == '(':
            balance += 1
            current_group.append(char)
        elif char == ')':
            balance -= 1
            current_group.append(char)
            # If balance is 0, the current group is complete
            if balance == 0:
                result.append(''.join(current_group))
                current_group = []
    
    return result
