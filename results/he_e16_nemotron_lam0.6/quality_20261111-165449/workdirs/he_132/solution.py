from collections import deque

def is_nested(string):
    stack = deque()
    max_depth = 0
    for char in string:
        if char == '[':
            stack.append(char)
            max_depth = max(max_depth, len(stack))
        elif char == ']':
            if not stack:
                return False
            stack.pop()
    return max_depth > 1
