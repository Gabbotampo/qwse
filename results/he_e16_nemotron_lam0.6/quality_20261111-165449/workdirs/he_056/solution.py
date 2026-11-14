from collections import deque

def correct_bracketing(brackets: str):
    """ brackets is a string of "<" and ">".
    return True if every opening bracket has a corresponding closing bracket.
    """
    stack = deque()
    for char in brackets:
        if char == "<":
            stack.append(char)
        else:  # char is ">"
            if not stack:
                return False
            stack.pop()
    return len(stack) == 0
