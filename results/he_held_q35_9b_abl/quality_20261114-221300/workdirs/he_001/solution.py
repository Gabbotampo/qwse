from typing import List


def separate_paren_groups(paren_string: str) -> List[str]:
    """ Input to this function is a string containing multiple groups of nested parentheses. Your goal is to
    separate those group into separate strings and return the list of those.
    Separate groups are balanced (each open brace is properly closed) and not nested within each other
    Ignore any spaces in the input string.
    >>> separate_paren_groups('( ) (( )) (( )( ))')
    ['()', '(())', '(()())']
    """
    result: List[str] = []
    current_group: List[str] = []
    depth: int = 0

    # Remove all spaces from the input string
    cleaned_string = ''.join(paren_string.split())

    for char in cleaned_string:
        if char == '(':
            depth += 1
            current_group.append(char)
        elif char == ')':
            depth -= 1
            current_group.append(char)
            # When depth returns to 0, we've completed a group
            if depth == 0:
                result.append(''.join(current_group))
                current_group = []
        # Ignore any other characters if present, though the problem implies only parens and spaces

    return result
